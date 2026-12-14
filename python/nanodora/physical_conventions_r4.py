# SPDX-License-Identifier: Apache-2.0
"""Conditional chemistry interpretations using ordinary textbook priors.

These rows are rankable candidate justifications, not unique deductions when
the observed inputs admit more than one underlying model.
"""

from fractions import Fraction
import math
import re
from unicodedata import normalize

from .organic_inference import _UNSAFE

_DEC = r"\d{1,7}(?:\.\d{1,12})?"
_HC_EV_NM = 1239.8419843320026
_VISIBLE_BANDS_NM = {
    # Working color bins. The choice near a bin boundary is not a calibrated
    # color measurement. NIH NICHD MIC Light Microscopy I (2022), pp. 32–33.
    "violet": (380.0, 430.0),
    "blue": (430.0, 500.0),
    "green": (500.0, 570.0),
    "yellow": (570.0, 590.0),
    "orange": (590.0, 620.0),
    "red": (620.0, 750.0),
}
_COLOR_ALIASES = {"purple": "violet"}


def _n(text):
    return " ".join(normalize("NFKC", text).casefold().split())


def _color_name(choice):
    hit = re.fullmatch(r"([a-z]+)(?:\s+light)?[.]?", _n(choice))
    return _COLOR_ALIASES.get(hit[1], hit[1]) if hit else None


def _stokes_color(q, choices):
    if not re.search(r"\b(?:fluorescen\w*|dye|fluorophore|luminescen\w*)\b", q):
        return ()
    if not re.search(r"\b(?:colou?r of (?:the )?(?:light|photon).{0,70}\babsorbed|absorption colou?r|absorbed colou?r|colou?r (?:is|was) absorbed)\b", q):
        return ()
    if re.search(r"\b(?:anti[- ]stokes|multiphoton|upconversion|not absorbed|does not absorb|except|reflected light)\b", q):
        return ()
    emitted = re.findall(
        rf"\b(?:emit(?:s|ted|ting)?\s+(?:light|(?:a )?photons?)\s+(?:with (?:an? )?|(?:of|at) (?:an? )?)?|"
        rf"emission (?:peak|wavelength|energy)\s*(?:=|is|of|at)?\s*)"
        rf"(?:an?\s+)?(?:energy\s*(?:of|=|is|:)\s*|wavelength\s*(?:of|=|is|:)\s*)?"
        rf"({_DEC})\s*(ev|nm|nanomet(?:ers|res))\b", q,
    )
    if len(emitted) != 1:
        return ()
    value, unit = emitted[0]
    value = float(value)
    if not value > 0:
        return ()
    wavelength = _HC_EV_NM / value if unit == "ev" else value
    if not math.isfinite(wavelength) or not 380.0 < wavelength <= 750.0:
        return ()
    names = [_color_name(c) for c in choices]
    if len(set(names)) != len(names) or not all(n in _VISIBLE_BANDS_NM for n in names):
        return ()

    # Direct observations and an explicitly reported shift are data, not priors.
    absorption = re.findall(rf"\b(?:absorption|excitation) (?:peak|wavelength)\s*(?:equals|=|is|at|of|:)\s*({_DEC})\s*nm\b", q)
    shifts = re.findall(rf"\b(?:stokes|spectral) shift\s*(?:equals|=|is|of|:)\s*({_DEC})\s*nm\b", q)
    if len(absorption) > 1 or len(shifts) > 1:
        return ()
    if re.search(r"\b(?:stokes|spectral) shift\b", q) and not shifts and re.search(r"\b(?:stokes|spectral) shift\b[^?]{0,24}\d", q):
        return ()
    if len(absorption) == 1 or len(shifts) == 1:
        shifted = wavelength - float(shifts[0]) if shifts else None
        measured = float(absorption[0]) if absorption else shifted
        if shifted is not None and not math.isclose(measured, shifted, abs_tol=0.5, rel_tol=0):
            return ()
        matched = [i for i, n in enumerate(names) if _VISIBLE_BANDS_NM[n][0] <= measured < _VISIBLE_BANDS_NM[n][1]]
        if len(matched) != 1:
            return ()
        i = matched[0]
        return ((i, "visible_absorption_color_from_wavelength", float(measured), "nm", (
            f"emission_wavelength_nm={wavelength:.6g}",
            "uses_reported_absorption_peak_or_stokes_shift",
            "color_binned_on_standard_visible_wavelength_intervals",
        )),)

    # Ordinary one-photon fluorescence motivates only the sign of the
    # shift. When multiple options remain, prefer the one requiring less
    # energetic displacement, an explicit conditional ranking prior.
    feasible = []
    for i, n in enumerate(names):
        low, high = _VISIBLE_BANDS_NM[n]
        if low < wavelength:
            feasible.append((max(0.0, wavelength - high), i))
    feasible.sort()
    if not feasible or len(feasible) > 1 and math.isclose(feasible[0][0], feasible[1][0], abs_tol=0.05, rel_tol=0):
        return ()
    _, i = feasible[0]
    return ((i, "normal_fluorescence_smallest_positive_shift_prior", f"{names[i]} conditional; emission {wavelength:.4g} nm", None, (
        "emission_wavelength_from_E=hc/lambda_or_reported_peak",
        "assume_normal_positive_stokes_shift_from_one_photon_excitation",
        "rank_compatible_visible_bands_by_smallest_required_positive_shift",
        "emission_alone_does_not_determine_measured_absorption",
    )),)


def _hydrocarbon_pair(q, choices):
    if re.search(r"\b(?:non[- ]equimolar|not equimolar|unequal mol(?:ar amounts|e fractions))\b", q):
        return ()
    if not all((
        len(re.findall(r"\bequimolar\b", q)) >= 2,
        re.search(r"\b(?:disproportionation|disproportionates?)\b", q),
        re.search(r"\b(?:hydrogenation|fully hydrogenating)\b", q),
        re.search(r"\b(?:only one|one and the same|same single) (?:hydrocarbon|substance|product)\b", q),
        re.search(r"\b(?:bromine water|bromine test)\b", q),
        re.search(r"\b(?:does not|doesn't|cannot|did not) (?:decolou?rizes?|decolou?rise|consume)\b", q),
        re.search(r"\b(?:solvent)\b", q),
        re.search(r"\b(?:total|combined|sum)\b.{0,50}\bhydrogen atoms\b", q),
    )):
        return ()
    obs = re.findall(rf"\b(?:mass fraction of hydrogen|hydrogen mass fraction|mass percent(?:age)? of hydrogen)\s*(?:is|=|of|:)\s*({_DEC})\s*%", q)
    if len(obs) != 1:
        return ()
    pct = Fraction(obs[0])
    # C=12, H=1 in the nominal classroom convention. Allow the
    # displayed fraction to be either rounded or truncated.
    lp = len(obs[0].split(".")[-1]) if "." in obs[0] else 0
    if abs(pct - Fraction(100, 7)) > Fraction(1, 10**lp):
        return ()

    # Option support: same carbon skeleton on hydrogenation, ordinary
    # monocyclic saturated solvent C_nH_2n, and ordinary monocyclic arene
    # C_nH_(2n-6) for the other endpoint under the no-Br2-consumption model.
    stated_n = [int(explicit or natural) for explicit,natural in re.findall(
        r"\b(?:n\s*=\s*(\d{1,2})\b|contains?\s+(\d{1,2})\s+carbon atoms?\b)", q)]
    if len(set(stated_n)) > 1:
        return ()
    feasible = []
    for i,c in enumerate(choices):
        read = re.fullmatch(r"\s*(\d{1,3})(?:\s+(?:hydrogens?|hydrogen atoms?))?\s*[.]?\s*",c,re.I)
        if not read:
            return ()
        h = int(read[1])
        n, r = divmod(h+6,4)
        if r == 0 and 6 <= n <= 20 and (not stated_n or n == stated_n[0]):
            feasible.append((n,h,i))
    if len(set(h for _,h,_ in feasible)) != len(feasible) or not feasible:
        return ()
    feasible.sort()
    n,h,i = feasible[0]
    return ((i,"monocyclic_disproportionation_minimum_common_solvent_prior",float(h),"atoms",(
        "14.3 wt% H is consistent with nominal C_nH_2n; it does not fix n",
        "assume saturated monocyclic and monocyclic arene endpoints from the reaction description",
        "equal_moles_and_conserved_H_give_total=2n+(2n-6)",
        f"compatible_carbon_counts={tuple(k for k,_,_ in feasible)}",
        (f"prefer_smallest_compatible_common_solvent_skeleton_C{n}; other_homologues_not_excluded"
         if len(feasible)>1 else f"only_compatible_listed_skeleton_C{n}"),
    )),)


_ARYL_SUBSTITUENTS = {
    "CH3": "alkyl_methyl",
    "C2H5": "alkyl_ethyl",
    "CH2CH3": "alkyl_ethyl",
    "CL": "chlorine",
    "NO2": "nitro",
    "COOH": "carboxy",
    "CO2H": "carboxy",
    "COOCH3": "carboxylic_ester",
    "CO2CH3": "carboxylic_ester",
    "COOC2H5": "carboxylic_ester",
    "CO2C2H5": "carboxylic_ester",
    "COOCH2CH3": "carboxylic_ester",
}
_ARYL_NAMES = {
    "toluene": "alkyl_methyl",
    "methylbenzene": "alkyl_methyl",
    "ethylbenzene": "alkyl_ethyl",
    "chlorobenzene": "chlorine",
    "nitrobenzene": "nitro",
    "benzoic acid": "carboxy",
    "methyl benzoate": "carboxylic_ester",
    "ethyl benzoate": "carboxylic_ester",
}
_META_DIRECTING = frozenset({"nitro","carboxy","carboxylic_ester"})
_ORTHO_PARA_DIRECTING = frozenset({"alkyl_methyl","alkyl_ethyl","chlorine"})
# K. Le Roi Nelson, J. Org. Chem. 21 (1956), p. 147 and March's
# Advanced Organic Chemistry, 6th ed., Table 11.3. The historical ratios
# motivate a conditional Cl/Me pair only, not a complete kinetic ranking.
_HOMOLOGUE_PARTIAL_PAIRS = frozenset({("nitro","carboxy"),("nitro","carboxylic_ester"),("alkyl_methyl","chlorine")})


def _aryl_class(s):
    s=_n(s.strip(";.,"))
    if s in _ARYL_NAMES:
        return _ARYL_NAMES[s]
    s=s.upper().translate(str.maketrans({"С":"C","Н":"H","−":"-","–":"-","—":"-"}))
    m=re.fullmatch(r"C6H5\s*-?\s*([A-Z0-9]+)",s)
    return _ARYL_SUBSTITUENTS.get(m[1]) if m else None


def _para_bromination(q, choices):
    lower=_n(q)
    if not all((
        re.search(r"\b(?:electrophilic|eas)\b",lower),
        re.search(r"\b(?:bromine|bromination|monobromination)\b",lower),
        re.search(r"\bpara(?:[- ]isomer|[- ]isomers|[- ]product|[- ]products|\s+fraction)\b",lower),
        re.search(r"\b(?:fraction|distribution|ratio|percent(?:age)?|yield)\b",lower),
        re.search(r"\b(?:order|rank|sort|arrange)\b",lower),
    )):
        return ()
    if re.search(r"\b(?:different (?:solvents|conditions)|radical|side[- ]chain|photobromination|given measured data)\b",lower):
        return ()
    if re.search(r"\b(?:decreasing|descending)\b",lower):
        descending=True
    elif re.search(r"\b(?:increasing|ascending)\b",lower):
        descending=False
    else:
        return ()
    records=re.findall(r"(?m)^\s*(\d{1,2})\s*[).:]\s*([^\n]+)$",q)
    if not 3 <= len(records) <= 8:
        return ()
    groups={int(i):_aryl_class(s) for i,s in records}
    if len(groups)!=len(records) or None in groups.values() or len(set(groups.values()))!=len(groups):
        return ()
    relations=set(_HOMOLOGUE_PARTIAL_PAIRS)
    relations.update((m,o) for m in _META_DIRECTING for o in _ORTHO_PARA_DIRECTING)
    present=set(groups.values())
    required={(a,b) for a,b in relations if a in present and b in present}
    if not required:
        return ()
    winners=[]
    for i,c in enumerate(choices):
        c=_n(c)
        if re.fullmatch(r"\d{1,2}(?:\s*<\s*\d{1,2}){2,7}",c):
            ascending=True
        elif re.fullmatch(r"\d{1,2}(?:\s*>\s*\d{1,2}){2,7}",c):
            ascending=False
        elif re.fullmatch(r"\d{1,2}(?:\s*[,;]\s*\d{1,2}){2,7}",c):
            ascending=not descending
        else:
            return ()
        seq=[int(v) for v in re.findall(r"\d{1,2}",c)]
        if len(seq)!=len(groups) or set(seq)!=set(groups):
            return ()
        if ascending == descending:
            # Explicit operator conflicts with required output direction.
            continue
        tick={groups[num]:j for j,num in enumerate(seq if ascending else seq[::-1])}
        if all(tick[a]<tick[b] for a,b in required):
            winners.append((i,seq))
    if len(winners)!=1:
        return ()
    i,seq=winners[0]
    return ((i,"conditional_aryl_para_selectivity_partial_order","<".join(str(v) for v in (seq if not descending else seq[::-1])),None,(
        "compare_fractions_within_each_monobrominated_isomer_mixture_not_overall_rates",
        "under_ordinary_textbook_EAS_defaults_meta_directors_usually_have_lower_para_fractions",
        "among_the_listed_common_EWGs_nitro_more_strongly_disfavors_para_than_carboxy_groups_in_qualitative_model",
        "historical_reference_bromination_isomer_ratios_motivate_para_Cl_above_para_Me_under_comparable_conditions",
        f"only_one_listed_order_survives_{len(required)}_partial_constraints; no_measured_full_ranking_or_universal_solvent_claim",
    )),)


def find_physical_conventions_r4(question, choices):
    if not isinstance(question,str) or not 0<len(question)<=3000 or _UNSAFE.search(question):
        return ()
    if not 2<=len(choices)<=12 or any(not isinstance(c,str) or len(c)>300 or _UNSAFE.search(c) for c in choices):
        return ()
    q=normalize("NFKC",question)
    compact=_n(q)
    return (*_stokes_color(compact,choices), *_hydrocarbon_pair(compact,choices), *_para_bromination(q,choices))
