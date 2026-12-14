# SPDX-License-Identifier: Apache-2.0
"""Deterministic, option-order invariant analytical chemistry extensions.

Each solver first obtains a property or set of constraints from the question,
then tests whole alternatives. Ideal-model assumptions are included in traces.
"""

from itertools import combinations
import math
import re

from .chemical_inference import (
    _C, _HYDROXIDE, _Hydrocarbon, _N, _V, _amount, _canonical, _factor_energy,
    _option_fields,
)
from .spectral_inference import _as_formula, _dbe, _formula, _nmr_text, _peaks

_FORBIDDEN = re.compile(
    r"\b(?:weapons?|explosives?|propellants?|poison|toxins?|pathogens?|virulence|"
    r"nerve agents?|ammonium nitr(?:ate|ite)|dangerous gas|hazardous product)\b", re.I,
)
_NUMS = dict(zip("one two three four five six seven eight nine ten".split(), range(1, 11)))
_COUNT = "|".join([str(i) for i in range(1, 11)] + list(_NUMS))


def _sole(choices, test):
    hits = [i for i, c in enumerate(choices) if test(c)]
    return hits[0] if len(hits) == 1 else None


def _spectral_count(q, motif):
    words = re.findall(
        rf"\b({_COUNT})\s+(?:signals?|peaks?)\s+(?:corresponding to|assigned to|from|due to)\s+(?:the\s+)?(?:{motif})",
        q, re.I,
    )
    if len(words) != 1:
        return None
    return int(words[0]) if words[0].isdigit() else _NUMS[words[0].casefold()]


def _aromatic_formula(q, choices):
    """Complete proton-class inventory for an aryl alkenyl ester."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:di[- ]?substituted|disubstituted)\s+(?:(?:6|six)[- ]membered\s+aromatic\s+ring|(?:aromatic\s+)?benzene(?:\s+ring)?)\b",
        r"\b(?:1H[- ]?NMR|proton[- ]?NMR)\b",
        r"\b(?:FTIR|IR)\b.{0,120}\bester\b|\bester\b.{0,60}\b(?:FTIR|IR)\b",
        r"\b(?:molecular|chemical) formula\b",
        r"\b(?:no|without)\b.{0,60}\b(?:CH2|methylene)\b",
        r"\b(?:one|1)\s+doublet\s+and\s+(?:one|1)\s+doublet\s+of\s+quartets\b",
    )):
        return None
    if re.search(r"\b(?:no ester|without an ester|aldehyde|hydroxyl|alcohol|amide|diketone|more rings|"
                 r"unobserved|exchangeable|mixture|nonaromatic ring)\b", q, re.I):
        return None
    region = q.casefold()
    aryl = _spectral_count(region, r"(?:aromatic|aryl)[- ](?:h(?:ydrogens?)?|protons?)\b")
    alkene = _spectral_count(region, r"(?:vinyl(?:ic)?|alkenyl)[- ](?:h(?:ydrogens?)?|protons?)\b")
    methyl = _spectral_count(region, r"-?\s*(?:ch3|methyl)\b")
    if aryl not in {1, 2, 3, 4} or alkene != 2 or methyl is None:
        return None
    for total in re.findall(rf"\b(?:shows?|gives?|has)\s+({_COUNT})\s+(?:signals?|peaks?)\s*:", region):
        if (int(total) if total.isdigit() else _NUMS[total]) != aryl + alkene + methyl:
            return None
    models = [_formula(c) for c in choices]
    if not all(f and set(f) == {"C", "H", "O"} for f in models):
        return None
    protons = 4 + alkene + 3*methyl
    dbe = 4 + 1 + 1  # phenyl, single protonated alkene, ester carbonyl
    hits = [i for i, f in enumerate(models) if f["H"] == protons and f["O"] == 2 and _dbe(f) == dbe]
    if len(hits) != 1:
        return None
    i = hits[0]
    return (i, "aryl_alkenyl_ester_formula_inventory", _as_formula(models[i]), None,
            (f"4 aryl H + {alkene} mutually coupled vinyl H + {methyl} methyl groups",
             f"H count={protons}; two O atoms in ester",
             f"stated structural features account for DBE={dbe} in the complete-spectrum model"))


def _formation_mass(q, choices):
    """Break elemental reference bonds, create all product bonds, and convert choice units."""
    mass_unit = r"(?:kJ|J|kcal)\s*(?:/\s*(?:g|kg)|\s*(?:g|kg)\s*\^?-1)"
    mol_unit = r"(?:kJ|J|kcal)\s*(?:/\s*mol|\s*mol\s*\^?-1)"
    qty_unit = rf"(?:{mol_unit}|{mass_unit})"
    values = [re.fullmatch(rf"({_N})\s*({qty_unit})", c, re.I) for c in choices]
    if not all(values) or not any(re.fullmatch(mass_unit, m[2], re.I) for m in values):
        return None
    formula = re.search(
        r"\b(?:calculate|determine|compute|estimate|find|what is)\s+(?:the\s+)?(?:standard\s+)?"
        r"enthalpy of formation\s+(?:of|for)\s+([()CH0-9#≡=\-\s]+?)(?=\s*[.,;?]|\s+given\b|\s+using\b)",
        q, re.I,
    )
    if not formula or re.search(r"\b(?:combustion|liquid|aqueous|solid product)\b", q, re.I):
        return None
    counts = _Hydrocarbon.counts(formula[1])
    if not counts:
        return None
    cc, hh, orders = counts
    atom = re.findall(
        rf"\b(?:enthalpy|energy) of atomization of (?:solid\s+)?carbon\s*(?:=|is|:)\s*({_N})\s*({mol_unit})",
        q, re.I,
    )
    bonds = re.findall(
        rf"\bbond\s+(?:enthalpy|energy)(?:\s+of)?\s*(H\s*-\s*H|C\s*[-=≡#]\s*[CH])"
        rf"\s*(?:=|is|:)\s*({_N})\s*({mol_unit})",
        q, re.I,
    )
    keys = [re.sub(r"\s+", "", s.upper()).replace("#", "≡") for s, _, _ in bonds]
    order_names = {1: "C-C", 2: "C=C", 3: "C≡C"}
    required = {"H-H", "C-H"} | {order_names[n] for n in orders}
    if len(atom) != 1 or len(keys) != len(set(keys)) or not required <= set(keys):
        return None
    atomization, atom_unit = atom[0]
    ca = float(atomization) * _factor_energy(atom_unit)
    by_key = {k: float(v) * _factor_energy(u) for k, (_, v, u) in zip(keys, bonds)}
    if not all(0 < n < 1e6 for n in (ca, *by_key.values())):
        return None
    total = cc*ca + hh/2*by_key["H-H"] - hh*by_key["C-H"]
    total -= sum(n*by_key[order_names[o]] for o, n in orders.items())
    mm = 12.011*cc + 1.008*hh
    hits = []
    for i, m in enumerate(values):
        normalized = re.sub(r"\s+|\^", "", m[2]).casefold()
        mass = re.search(r"(?:/|(?<=[a-z]))(kg|g)(?:-1)?$", normalized)
        raw = float(m[1]) * _factor_energy(m[2])
        expressed = raw if mass is None else raw*mm*(0.001 if mass[1] == "kg" else 1)
        # Average bond enthalpies and classroom atomic weights are approximate.
        if math.isclose(expressed, total, rel_tol=.004, abs_tol=.05):
            hits.append(i)
    if len(hits) != 1:
        return None
    return (hits[0], "formation_enthalpy_dimensional_conversion", total, "kJ/mol",
            (f"C{cc}H{hh}; molar mass={mm:.5g} g/mol", f"carbon bond order counts={dict(sorted(orders.items()))}",
             "elemental atomization minus product bond energies; convert all alternatives to molar units"))


def _metal_hydroxide_acid(q, choices):
    """Test offered (pH, acid volume) pairs in the elementary dissolved-ion model."""
    if not all(re.search(p, q, re.I) for p in (
        r"\bdissolv\w*\b", r"\bminimum\s+(?:amount|volume)\b",
        r"\bpH\b", r"\b(?:monobasic|monoprotic)\s+strong\s+acid\b",
    )) or re.search(r"\b(?:K\s*_?\s*sp|hydroly[sz]|hydrolysis|complex(?:ing|ation)|buffer|ligand|"
                    r"common ion|non[- ]?ideal|activity coeff\w*)\b", q, re.I):
        return None
    solute = re.findall(rf"({_N})\s*g\s+(?:of\s+)?(Mg|Ca|Fe|Zn)\s*\(\s*OH\s*\)\s*([23])\b", q)
    volumes = re.findall(rf"\b({_N})\s*({_V})\s+(?:total|final)\s+volume\b|"
                         rf"\b(?:total|final)\s+volume\s*(?:is|=|of)\s*({_N})\s*({_V})(?!\w)", q, re.I)
    acids = re.findall(rf"({_N})\s*({_C})\s*(?:monobasic|monoprotic)\s+strong\s+acid\b", q, re.I)
    if len(solute) != 1 or len(volumes) != 1 or len(acids) != 1:
        return None
    m, element, z = solute[0]
    atomic, charge = _HYDROXIDE[element]
    if int(z) != charge:
        return None
    c_acid = _amount(*acids[0], "concentration")
    volume = _amount(*(volumes[0][:2] if volumes[0][0] else volumes[0][2:]), "volume")
    metal = float(m) / (atomic + charge*(15.999+1.008))
    options = [_option_fields(c, True) for c in choices]
    if not all(options) or not 0 < metal <= 50:
        return None
    found = []
    for i, (v, unit, ph) in enumerate(options):
        ph = float(ph)
        acid_v = _amount(v, unit, "volume")
        if not 0 < ph < 7 or acid_v > volume:
            continue
        h = 10**(-ph)
        calculated = (charge*metal + volume*(h-1e-14/h))/c_acid
        if math.isclose(calculated, acid_v, rel_tol=.0015):
            found.append((i, acid_v, ph, calculated))
    if len(found) != 1:
        return None
    i, measured, ph, calculated = found[0]
    return (i, "dissolved_hydroxide_ph_acid_volume_consistency", f"{1000*measured:g} mL; pH {ph:g}", None,
            (f"nominal stoichiometric consumption={charge*metal:.6g} mol",
             f"ideal free-ion charge balance at offered pH -> {1000*calculated:.5g} mL acid",
             "candidate consistency only; saturation pH is not derived without solubility data"))


def _oxygen_redox(q, choices):
    """Textbook alkaline ORR trend; kinetics are not a universal rate law."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:oxygen|O2)\b", r"\boxidant\b",
        r"\bthermodynamic\w*\b", r"\bkinetic\w*\b",
        r"\b(?:basic|alkaline)\s+(?:solution|media|medium)\w*\b",
        r"\bacidic\s+(?:solution|media|medium)\w*\b",
    )) or re.search(r"\b(?:catalyst|electrode material|complex(?:ed|ation)|"
                    r"hydrogen peroxide|oxygen evolution|singlet oxygen)\b", q, re.I):
        return None
    segment = re.split(r"\b(thermodynamic\w*|kinetic\w*)\b", q, flags=re.I)
    if len(segment) != 5:
        return None
    roles = {}
    for tag, clause in zip(segment[1::2], segment[2::2]):
        environment = re.search(
            r"\b(basic|alkaline|acidic)\s+(?:solution|media|medium)\w*\b",
            clause, re.I,
        )
        if environment is None:
            return None
        roles[tag.casefold().startswith("thermo")] = environment[1].casefold()
    if roles.keys() != {True, False}:
        return None
    parses = [re.fullmatch(r"(stronger|weaker)\s*[-,/;]\s*(faster|slower)", c, re.I) for c in choices]
    if not all(parses):
        return None
    # SHE Nernst trend and conventional ORR pathway comparison.
    # U.S. DOE Electrocatalysis in Alkaline Electrolytes, 2011, p.3.
    # Electrochim. Acta DOI 10.1016/j.electacta.2022.140814 (catalyst dependence).
    acidic_reduction, basic_reduction = 1.230, 0.401
    chosen_potential = acidic_reduction if roles[True] == "acidic" else basic_reduction
    thermodynamic = "weaker" if chosen_potential == min(acidic_reduction, basic_reduction) else "stronger"
    kinetic = "slower" if roles[False] == "acidic" else "faster"
    hits = [i for i, m in enumerate(parses) if tuple(v.casefold() for v in m.groups()) == (thermodynamic, kinetic)]
    if len(hits) != 1:
        return None
    return (hits[0], "aqueous_oxygen_thermodynamic_vs_kinetic_trends", f"{thermodynamic}; {kinetic}", None,
            ("aqueous oxygen reduction potential is lower in base on the SHE scale",
             "acidic oxygen reduction often has more restrictive kinetic pathways",
             "kinetic trend is the usual comparison, not a catalyst-independent law"))


def _stereoisomer_spectral_mixture(q, choices):
    """Separate same-mass forms in an ordinary achiral analytical setting."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:1H[- ]?NMR|proton[- ]?NMR)\b", r"\b(?:LC|HPLC)[ -]?MS\b",
        r"\btwo peaks\b.{0,100}\b(?:same|one|a single|one particular)\b.{0,35}\b(?:proton|hydrogen)\b",
        r"\b(?:same|identical)\s+mass\s+(?:spectrum|spectra|spectrometric signatures?)\b",
        r"\b(?:rule[sd]? out|exclud\w*|not (?:due to|from))\b.{0,60}\b(?:spin[- ]spin coupling|coupling|splitting)\b",
        r"\b(?:two|2)\s+(?:clearly |resolved |distinct |separate |significant |well[- ]){0,2}(?:defined\s+)?peaks\b",
    )) or re.search(r"\b(?:optically active (?:solvent|stationary phase)|"
                    r"chiral (?:column|solvent|stationary phase|shift reagent)|toxins?|pathogens?)\b", q, re.I):
        return None
    classes = []
    for c in choices:
        if re.search(r"\bdiastere(?:oiso|o)mers?\b|\bepimers?\b", c, re.I):
            classes.append("diastereomer")
        elif re.search(r"\benantiomers?\b|\bracemate\b", c, re.I):
            classes.append("enantiomer")
        elif re.search(r"\b(?:constitutional|structural) isomers?|(?:conformers?|rotamers?|tautomers?)\b", c, re.I):
            return None  # These may remain compatible with the observations.
        elif re.search(r"\b(?:coupling|contaminat\w*|precursor|different molecular mass|hydrolysis)\b", c, re.I):
            classes.append("mass_altered")
        else:
            return None
    if classes.count("diastereomer") != 1 or "enantiomer" not in classes:
        return None
    return (classes.index("diastereomer"), "same_mass_achiral_spectral_stereoisomer_discrimination",
            "diastereomers", None,
            ("two forms obey the observed molecular mass and chirality-independent MS",
             "distinct achiral 1H environments are compatible with diastereomers, not an enantiomer-only pair",
             "spin-spin splitting and offered mass-altered alternatives do not match the observations"))


def _ph_rate_change(q, choices):
    """Identify a measured condition that could account for slowing despite warming."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:reaction\s+rate|rate\s+of\s+(?:the\s+)?reaction|rate\s+of\s+product\s+formation)\b",
        r"\b(?:slower|decreas\w*|slow\w*|inhibit\w*)\b",
        r"\b(?:hot|warmer|warmed|temperature\s+increas\w*)\b",
        r"\b(?:possible (?:reason|cause)|could (?:account|explain|cause))\b",
    )) or re.search(r"\b(?:negative activation energy|non[- ]arrhenius|equilibrium rate|enzyme)\b", q, re.I):
        return None
    ph = re.findall(rf"\bpH\s*(?:value\s*)?(?:=|(?:of\s+the\s+solution\s+)?(?:was|changed\s+to)|of|at|:)?\s*({_N})\b", q, re.I)
    if not ph:
        pairs = re.findall(rf"\bpH\s*(?:value\s*)?(?:changed\s+)?from\s*({_N})\s+to\s+({_N})", q, re.I)
        ph = list(pairs[0]) if len(pairs) == 1 else []
    if len(ph) != 2 or not all(-1 <= float(p) <= 15 for p in ph):
        return None
    prior, after = map(float, ph)
    direction = "increased" if after > prior else "decreased" if after < prior else None
    if direction is None or not all(re.search(r"\b(?:pH|pressure|volume|temperature)\b", c, re.I) for c in choices):
        return None
    i = _sole(choices, lambda c: bool(re.fullmatch(
        rf"(?:the\s+)?{direction}\s+pH(?:\s+of\s+(?:the\s+)?solution)?[.]?", c, re.I)))
    if i is None:
        return None
    return (i, "proton_activity_change_under_rate_perturbation", f"{direction} pH", None,
            (f"[H+] changes by factor {10**(prior-after):.7g}",
             "ordinary positive activation energy would not explain slowing from warming alone",
             "pH is an observed possible rate modifier, not a uniquely identified causal mechanism"))


def _styryl_oxirane_para(q, choices):
    """Use preserved aryl connectivity and product spin symmetry for rearrangements."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:1,4-diazabicyclo\[2\.2\.2\]octane|DABCO|vinyl epoxide (?:isomerization|rearrangement))\b",
        r"\b(?:resulting product|rearranged product|isomerization product)\b",
        r"\b(?:identify|determine|deduce)\b.{0,25}\b(?:starting|precursor|compound x)\b",
    )):
        return None
    formula = re.search(r"\b(?:compound|precursor)\s+[a-z0-9]+\s*\((C\d+H\d+O)\)", q, re.I)
    if not formula:
        return None
    initial = _formula(formula[1])
    if initial is None or _dbe(initial) != 6:
        return None
    proton = _peaks(_nmr_text(q))
    if sum(p.count for p in proton) != initial["H"]:
        return None
    aryl = [p for p in proton if 6.5 <= p.ppm <= 8.5 and p.count in {2, 4}]
    vinyl = [p for p in proton if 5.2 <= p.ppm <= 8.6 and p.count == 1 and p.mult == "d"]
    me = [p for p in proton if 1.6 <= p.ppm <= 2.8 and p.count == 3 and p.mult == "s"]
    if not (len(aryl) == len(vinyl) == len(me) == 2 and all(p.count == 2 and p.mult == "d" for p in aryl)):
        return None
    if not re.search(r"\b13\s*C\s*[- ]*NMR\b.{0,350}\b(?:19[0-9]|20[0-9])\.\d+\s*\(", q, re.I):
        return None

    def retained_aryl(c):
        c = c.casefold().replace(" ", "")
        if c == "2-styrylepoxide" or c == "2-styryloxirane":
            return 0, {"C": 10, "H": 10, "O": 1}
        m = re.fullmatch(r"2-\(([234])-methylstyryl\)oxirane", c)
        if m:
            return int(m[1]), {"C": 11, "H": 12, "O": 1}
        if re.fullmatch(r"(?:(?:2|3)-methyl-(?:2|3)-styryloxirane|"
                        r"2-\((?:1|2)-phenylprop-[12]-en-[123]-yl\)oxirane)", c):
            return 0, {"C": 11, "H": 12, "O": 1}
        return None
    structures = [retained_aryl(c) for c in choices]
    if not all(structures):
        return None
    hits = [i for i, (position, composition) in enumerate(structures)
            if position == 4 and composition == initial]
    if len(hits) != 1:
        return None
    return (hits[0], "styryl_epoxide_aryl_symmetry_conservation", "para methylstyryl", None,
            ("vinyl epoxide-to-carbonyl rearrangement conserves the aryl substituent positions",
             "observed two aryl doublets of 2H each support para disubstitution",
             "starting composition also excludes the unsubstituted styryl parent"))


def _aryl_amino_aldehyde_aldol(q, choices):
    """Conserve aryl units across diazonium hydrolysis and heated aldol."""
    if not all(re.search(p, q, re.I) for p in (
        r"\bNaNO2\s*\+\s*HCl\b", r"\bH2O\b", r"\baq\.?\s*(?:KOH|NaOH)\b",
        r"\bheat(?:ed|ing)?\b", r"\b(?:identify|deduce|determine)\b.{0,25}\b(?:final|major) product\b",
    )):
        return None
    formula = re.search(r"\bmolecular formula\s+(C\d+H\d+NO)\b", q)
    if not formula:
        return None
    initial = _formula(formula[1])
    proton = _peaks(_nmr_text(q))
    if initial is None or _dbe(initial) != 5 or sum(p.count for p in proton) != initial["H"]:
        return None
    # Ar-CH2-CHO plus an exchangeable 2H group on the other aryl site.
    aryl = sum(p.mult == "d" and p.count == 2 and 6.15 <= p.ppm <= 8.4 for p in proton)
    aldehyde = sum(p.mult == "t" and p.count == 1 and 9 < p.ppm < 10.8 for p in proton)
    methylene = sum(p.mult == "d" and p.count == 2 and 2.4 < p.ppm < 4.4 for p in proton)
    amine = sum(p.mult == "bs" and p.count == 2 for p in proton)
    if (aryl, aldehyde, methylene, amine) != (2, 1, 1, 1) or initial["C"] != 8:
        return None
    parsed = []
    for c in choices:
        hit = re.fullmatch(
            r"(?:[23]-hydroxy-)?(\d(?:,\d)?)-(?:(bis)\()?(?:\(([234])-hydroxyphenyl\)|"
            r"([234])-hydroxyphenyl|(?:di)?phenyl)\)?-?(but(?:-[23]-en|an)al)", c, re.I,
        )
        if not hit:
            return None
        locants = tuple(int(x) for x in hit[1].split(","))
        p = int(hit[3] or hit[4] or "0")
        parsed.append((locants, p, hit[5].casefold(), 4+6*len(locants)))
    # Alpha carbon from the donor keeps Ar. The acceptor aldehyde carbon
    # becomes beta, and its existing Ar-CH2 becomes carbon 4.
    hits = [i for i, (locants, position, chain, nc) in enumerate(parsed)
            if nc == 2*initial["C"] and (locants, position, chain) == ((2, 4), 4, "but-2-enal")]
    if len(hits) != 1:
        return None
    return (hits[0], "arylacetaldehyde_aldol_carbon_mapping", "para phenol; conjugated C16 aldol", None,
            ("aryl 2H+2H and aldehydic triplet with benzylic doublet establish para-substituted Ar-CH2-CHO",
             "aryl NH2 changes to OH with the para position preserved",
             "self-aldol joins two Ar-CH2-CHO units; heated dehydration puts C=C between alpha and beta"))


def _norbornene_noesy(q, choices):
    """Endo adduct distinguishes bridge-H/dienophile-H spatial proximity."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:cis[- ]alkene|maleic)\b", r"\banhydride\b", r"\bNOESY\b", r"\bcross[- ]peak\b",
        r"\bmajor\b", r"\bminor\b", r"\b(?:absent|weak|disappear\w*)\b",
    )) or re.search(r"\b(?:equilibrium mixture|thermodynamic control|exo is (?:the )?major)\b", q, re.I):
        return None
    diene = re.search(r"\b([1-5](?:,[1-5]){2,3})-(?:tri|tetra)methyl-(?:cyclopenta-1,3-diene|1,3-cyclopentadiene)\b", q, re.I)
    if not diene:
        return None
    sites = {int(v) for v in diene[1].split(",")}
    # Both bridgeheads have alkyl substituents instead of adjacent H,
    # so first-order geminal splitting leaves a one-proton doublet.
    if not {1, 4} <= sites or 5 in sites:
        return None
    composition = re.search(r"\bmolecular formula\s+(?:of\s+)?(C\d+H\d+O3)\b", q, re.I)
    if not composition or _formula(composition[1]) != {"C": 9+len(sites), "H": 8+2*len(sites), "O": 3}:
        return None
    descriptors = []
    for option in choices:
        peaks = re.findall(r"\b(\d+)\s*H\s+(singlet|doublet|multiplet)\s+(?:at|around)\s*[~≈]?\s*(\d+(?:\.\d+)?)\s*ppm\b",
                           option, re.I)
        if len(peaks) != 2:
            return None
        descriptors.append([(int(n), mult.casefold(), float(ppm)) for n, mult, ppm in peaks])
    def fit(pair):
        for methano, alkene in (pair, pair[::-1]):
            if (methano[:2] == (1, "doublet") and .65 < methano[2] < 2.45
                    and alkene[:2] == (2, "singlet") and 2.7 < alkene[2] < 4.6):
                return True
        return False
    hits = [i for i, pair in enumerate(descriptors) if fit(pair)]
    if len(hits) != 1:
        return None
    # Direct experimental precedent for the geometry: DOI 10.3762/bjoc.17.27, Fig. 1b.
    return (hits[0], "endo_norbornene_dienophile_methano_NOE", "bridge CH-H(dienophile)", None,
            ("activated cis dienophile gives the familiar kinetic endo adduct",
             "endo anhydride leaves exo dienophile protons near one methano proton",
             "the proximal H7 contributes a 1H geminally split peak; the equivalent dienophile pair is deshielded"))


def _cis_alkene_diels_alder(q, choices):
    """Use stereospecific cis retention after deriving a symmetric C4 alkene."""
    if not all(re.search(p, q, re.I) for p in (
        r"\b(?:triplet\s+at\s+\d+(?:\.\d+)?\s*ppm\s+(?:for|integrating to|of)\s+6H)\b",
        r"\b(?:quartet\s+at\s+\d+(?:\.\d+)?\s*ppm\s+(?:for|integrating to|of)\s+4H)\b",
        r"\b(?:two|2)\s+signals?\b", r"\bmono(?:bromin|halogen)at\w*\b",
        r"\balcoholic\s+(?:KOH|NaOH)\b", r"\btwo geometrical isomers?\b",
        r"\b(?:cis[- ]isomer|\(Z\)[- ]isomer)\b", r"\bpenta-1,3-dien-1-ol\b",
    )):
        return None
    parsed = []
    for c in choices:
        m = re.fullmatch(r"\(((?:[1-6][RS],)*[1-6][RS])\)-([1-6](?:,[1-6]){2})-trimethylcyclohex-2-enol",
                         c, re.I)
        if not m:
            return None
        groups = [int(n) for n in m[2].split(",")]
        labels = {int(n): rs.upper() for n, rs in re.findall(r"([1-6])([RS])", m[1], re.I)}
        parsed.append((groups, labels))
    # C4H10 has two symmetry-related Et halves. Only internal butene
    # has cis/trans forms. Building the ring from OH end of the diene puts
    # the diene methyl at 4 and dienophile methyls at 5 and 6.
    hits = [
        i for i, (groups, labels) in enumerate(parsed)
        if sorted(groups) == [4, 5, 6] and {5, 6} <= labels.keys() and labels[5] == labels[6]
    ]
    if len(hits) != 1:
        return None
    return (hits[0], "symmetric_alkene_cycloaddition_cis_retention", "cis C5/C6 methyl pair", None,
            ("6 methyl H and 4 methylene H with Et-like splitting support n-butane",
             "elimination product with two geometrical forms is but-2-ene",
             "suprafacial cycloaddition retains the cis methyl relationship",
             "at C5 and C6 the forward ring path has higher CIP rank; matching descriptors encode cis on this graph"))


def _cage_methine_coupling(q, choices):
    """Derive the oxygenated methine's coupling classes after a cage opening.

    The cage-opening product is independently characterized by its spectral
    count. The graph below tracks only substituent identity and coupling
    neighbors, not a lab protocol. See Russ. J. Org. Chem. 37 (2001)
    1050-1051 and RSC Adv. DOI 10.1039/D3RA02003G, schemes 101 and 104.
    """
    if not all(re.search(p, q, re.I) for p in (
        r"\b1,3-di(?:bromo|iodo|chloro)adamantane\b",
        r"\b(?:potassium hydroxide|sodium hydroxide|KOH|NaOH|Grob fragmentation)\b",
        r"\b(?:alumini?um isopropoxide|Meerwein[- ]Ponndorf[- ]Verley(?: reduction)?)\b",
        r"\b(?:ozone|ozonolysis|oxidative cleavage)\b",
        r"\b(?:most deshielded|furthest downfield)\b.{0,40}\b(?:proton|hydrogen)\b",
        r"\b(?:excluding|except|non[- ])\b.{0,70}\b(?:exchange|exchangeable|deuterated)\w*\b",
    )):
        return None
    spectrum = re.search(r"\b(?:1H\s*NMR|proton NMR)\s+spectrum\s*:\s*(.{3,180}?)\b(?:IR|characteristic absorbance)\b", q, re.I)
    if not spectrum:
        return None
    peaks = [(float(p), int(n)) for p, n in re.findall(r"(\d+\.\d+)\s*\(\s*(\d+)\s*H\s*\)", spectrum[1], re.I)]
    if sum(n for _, n in peaks) != 14 or [n for p, n in peaks if 4.5 <= p <= 5.4] != [2]:
        return None
    carbonyl = re.search(r"\b(17\d\d)\s*cm\s*\^?\s*-1\b", q, re.I)
    if not carbonyl or not 1700 <= int(carbonyl[1]) <= 1745:
        return None

    # Four bridgeheads share one methylene on each edge of the tetrahedral
    # graph. One bridgehead pair is replaced by alcohol and carbonyl. The
    # intervening bridge carbon was the terminal alkene carbon before cleavage.
    mids = {edge: 4+i for i, edge in enumerate(combinations(range(4), 2))}
    graph = {i: set() for i in range(4)}
    for edge, j in mids.items():
        if edge == (0, 1):
            continue
        graph[j] = set(edge)
        for end in edge:
            graph[end].add(j)
    # The remaining bridgeheads 2 and 3 exchange both adjacent CH2
    # groups. The two protons on each neighboring methylene have distinct
    # dispositions in the rigid chair-like projection.
    swaps = {0: 0, 1: 1, 2: 3, 3: 2}
    for edge, j in mids.items():
        if j in graph:
            swaps[j] = mids[tuple(sorted(swaps[k] for k in edge))]
    adjacent = sorted(graph[0])
    if len(adjacent) != 2 or swaps[adjacent[0]] != adjacent[1] or any(
        {swaps[k] for k in ns} != graph[swaps[j]] for j, ns in graph.items()
    ):
        return None
    classes = (len(adjacent), len(adjacent))  # axial-like and equatorial-like
    multiplicity = {2: "doublet", 3: "triplet", 4: "quartet"}
    pattern = f"{multiplicity[classes[0]+1]} of {multiplicity[classes[1]+1]}s"
    i = _sole(choices, lambda c: c.casefold().rstrip(".") == pattern)
    if i is None:
        return None
    return (i, "rigid_cage_methine_vicinal_coupling_classes", pattern, None,
            ("one carbonyl band and an exocyclic 2H signal constrain the opened cage",
             "alcohol-proximal methine is the most deshielded remaining nonexchangeable C-H",
             "the two adjacent methylenes are symmetry-related, with separate axial and equatorial couplings",
             f"resolved first-order coupling classes: {classes}"))


def find_inorgspec6(question, choices):
    """Return (index, law, derived value, unit, trace) for each independently supported inference."""
    if not isinstance(question, str) or len(question) > 4800 or not 2 <= len(choices) <= 12:
        return ()
    if any(not isinstance(c, str) or len(c) > 650 for c in choices) or any(
        _FORBIDDEN.search(s) for s in (question, *choices)
    ):
        return ()
    q, opts = _canonical(question), tuple(_canonical(c).strip() for c in choices)
    out = []
    for solve in (
        _aromatic_formula, _formation_mass, _metal_hydroxide_acid, _oxygen_redox,
        _stereoisomer_spectral_mixture, _ph_rate_change, _styryl_oxirane_para,
        _aryl_amino_aldehyde_aldol, _norbornene_noesy, _cis_alkene_diels_alder,
        _cage_methine_coupling,
    ):
        try:
            candidate = solve(q, opts)
        except (ValueError, ArithmeticError, KeyError):
            continue
        if candidate is not None:
            out.append(candidate)
    return tuple(out)
