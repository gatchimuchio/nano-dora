# SPDX-License-Identifier: Apache-2.0
"""Ideal aqueous equilibria and thermochemical bookkeeping.

Each path separates recognized inputs, an independently derived chemical
property, and the complete-choice match. No reaction synthesis is performed.
"""

from collections import Counter
from decimal import Decimal, InvalidOperation
from dataclasses import dataclass
import math
import re
from unicodedata import normalize


_N = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?"
_V = r"(?:[µμu]?l|ml|[cdm]m\^?3|(?:milli|micro)?lit(?:er|re)s?)"
_C = r"(?:(?-i:M|mM|[µμu]M)|(?:[mµμu]?mol\s*(?:/\s*(?:l|dm\^?3|m\^?3)|\s+l\s*\^?-1)))"
_NUM_FULL = re.compile(_N, re.I)
_SPEC = {
    "hcl": ("anion", 1.0), "hydrochloric acid": ("anion", 1.0),
    "hbr": ("anion", 1.0), "hydrobromic acid": ("anion", 1.0),
    "hno3": ("anion", 1.0), "nitric acid": ("anion", 1.0),
    "strong monoprotic acid": ("anion", 1.0),
    "naoh": ("cation", 1.0), "sodium hydroxide": ("cation", 1.0),
    "koh": ("cation", 1.0), "potassium hydroxide": ("cation", 1.0),
    "lioh": ("cation", 1.0), "lithium hydroxide": ("cation", 1.0),
    "ca(oh)2": ("cation", 2.0), "calcium hydroxide": ("cation", 2.0),
    "ba(oh)2": ("cation", 2.0), "barium hydroxide": ("cation", 2.0),
    "sr(oh)2": ("cation", 2.0), "strontium hydroxide": ("cation", 2.0),
    "strong monobasic base": ("cation", 1.0),
    "ch3cooh": ("acetate", 0.0), "acetic acid": ("acetate", 0.0),
    "ethanoic acid": ("acetate", 0.0), "ch3coona": ("acetate", 1.0),
    "sodium acetate": ("acetate", 1.0), "potassium acetate": ("acetate", 1.0),
    "hcooh": ("formate", 0.0), "formic acid": ("formate", 0.0),
    "methanoic acid": ("formate", 0.0), "hcoona": ("formate", 1.0),
    "sodium formate": ("formate", 1.0), "potassium formate": ("formate", 1.0),
    "ha": ("stated weak acid", 0.0), "weak monoprotic acid": ("stated weak acid", 0.0),
}
_KA_STANDARD = {"acetate": 1.75e-5, "formate": 1.78e-4}
_S = "|".join(re.escape(x) for x in sorted(_SPEC, key=len, reverse=True))
_LIQUID = re.compile(
    rf"(?<![\w./+-])(?P<v>{_N})\s*(?P<vu>{_V})(?!\w)\s*"
    rf"(?:of\s+)?(?P<c>{_N})\s*(?P<cu>{_C})(?!\w)\s*"
    rf"(?:of\s+)?(?:aqueous\s+)?(?P<s>{_S})(?![\w(+\-])(?:\s+(?:aqueous\s+)?solution)?",
    re.I,
)
_SEPARATE = r"\b(?:instead|separately|respectively|without mixing|non-aqueous|nonideal|non-ideal|activity coefficients|evaporation|precipitat\w*|saturated)\b"
_ACID_STATE = r"p\s*h"


def _canonical(text):
    # Superscripts need a marker before NFKC so C≡C and 10^-n remain structural.
    superscript = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
    raw = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+", lambda m: "^" + m[0].translate(superscript), str(text))
    raw = normalize("NFKC", raw).translate(str.maketrans({"−": "-", "–": "-", "—": "-", "С": "C"}))
    raw = re.sub(r"\\(?:mathrm|text)\{([^{}]*)\}", r"\1", raw)
    raw = re.sub(r"\\(?:times|cdot)\b", "×", raw)
    raw = raw.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    raw = re.sub(r"\s*[×x*]\s*10\s*\^\s*(?:\{\s*([+-]?\s*\d+)\s*\}|([+-]?\s*\d+))",
                 lambda m: "e" + re.sub(r"\s+", "", m[1] or m[2]), raw, flags=re.I)
    return re.sub(r"\s+", " ", raw).strip()


def _amount(number, unit, kind):
    if len(number) > 30:
        raise ValueError("long numerical token")
    number = float(number)
    if not 0 < number <= 1e9:
        raise ValueError("number out of range")
    raw = re.sub(r"\s+", "", unit).replace("^", "").replace("µ", "μ")
    if kind == "volume":
        u = raw.casefold()
        scales = {"l": 1, "dm3": 1, "ml": .001, "cm3": .001, "mm3": 1e-6,
                  "ul": 1e-6, "μl": 1e-6, "m3": 1000}
        stem = re.fullmatch(r"(milli|micro)?lit(?:er|re)s?", u)
        return number * (scales[u] if u in scales else {None: 1, "milli": .001, "micro": 1e-6}[stem[1]])
    if raw in {"M", "mM", "uM", "μM"}:
        return number * {"M": 1, "mM": .001, "uM": 1e-6, "μM": 1e-6}[raw]
    m = re.fullmatch(r"([mμu]?)mol(?:/(l|dm3|m3)|(l)-1)", raw.casefold())
    if m:
        return number * {"": 1, "m": .001, "μ": 1e-6, "u": 1e-6}[m[1]] * (.001 if m[2] == "m3" else 1)
    raise ValueError("unknown concentration")


@dataclass(frozen=True)
class _Sample:
    name: str
    volume: float
    concentration: float


def _sample(m):
    return _Sample(m["s"].casefold(), _amount(m["v"], m["vu"], "volume"),
                   _amount(m["c"], m["cu"], "concentration"))


def _constants(q, weak):
    temperatures = [float(x) for x in re.findall(rf"({_N})\s*°\s*C\b", q, re.I)]
    pkw = re.findall(rf"\bpK\s*_?\s*w\s*(?:=|is)\s*({_N})", q, re.I)
    if len(pkw) > 1:
        return None
    if re.search(rf"{_N}\s*K\b", q) or re.search(r"\b(?:heated|elevated temperature|cooled)\b", q, re.I):
        return None
    if temperatures and any(abs(t - 25) > .25 for t in temperatures) and not pkw:
        return None
    if temperatures and max(temperatures) - min(temperatures) > .25:
        return None
    dissociation = re.findall(
        rf"\b(?P<kind>p?K\s*_?\s*a)(?:\s+of\s+(?P<subject>[\w() -]{{1,36}}?))?\s*(?:=|is)\s*(?P<number>{_N})",
        q, re.I,
    )
    if len(dissociation) > 1 or dissociation and len(weak) != 1:
        return None
    kas = dict(_KA_STANDARD)
    if dissociation:
        kform, subject, number = dissociation[0]
        name = next(iter(weak))
        if subject and subject.strip().casefold() not in {"the acid", "this acid", "acid", "the monoprotic acid"}:
            if _SPEC.get(subject.strip().casefold(), (None,))[0] != name:
                return None
        ka = float(number)
        if kform.casefold().startswith("p"):
            if not 0 < ka < 18:
                return None
            ka = 10**-ka
        if not 0 < ka < 1:
            return None
        kas[name] = ka
    if not weak <= kas.keys():
        return None
    p = float(pkw[0]) if pkw else 14.0
    if not 8 < p < 20:
        return None
    return 10**-p, kas


def _equilibrium(samples, water, constants):
    kw, kas = constants
    total_v = sum(s.volume for s in samples) + water
    fixed_charge = 0.0
    pools = Counter()
    for sm in samples:
        family, fixed = _SPEC[sm.name]
        moles = sm.volume * sm.concentration
        fixed_charge += moles * fixed * (-1 if family == "anion" else 1)
        if family not in {"cation", "anion"}:
            pools[family] += moles
    def charge(ph):
        h = 10**-ph
        conjugates = sum(n * kas[k] / (kas[k] + h) for k, n in pools.items())
        return total_v * (h - kw/h) + fixed_charge - conjugates
    lo, hi = -3.0, 22.0
    if not charge(lo) >= 0 >= charge(hi):
        return None
    for _ in range(100):
        mid = (lo + hi) / 2
        if charge(mid) > 0:
            lo = mid
        else:
            hi = mid
    ph = (lo + hi) / 2
    return ph, (f"total aqueous volume={total_v:.12g} L", f"fixed ionic charge={fixed_charge:.12g} mol",
                f"proton balance residual={abs(charge(ph)):.3g} mol")


def _number_matches(text, value):
    if not _NUM_FULL.fullmatch(text) or len(text) > 35:
        return False
    try:
        d = Decimal(text)
        exp = d.as_tuple().exponent
        return -60 <= exp <= 60 and abs(float(d) - value) <= .500001 * 10**exp + 1e-12 * max(1., abs(value))
    except (ValueError, OverflowError, InvalidOperation):
        return False


def _first_choice(choices, test):
    hits = [i for i, c in enumerate(choices) if test(_canonical(c))]
    return hits[0] if len(hits) == 1 else None


def _ph_match(text, value):
    pick = re.fullmatch(rf"(?:pH\s*[:=]?\s*)?({_N})(?:\s*pH(?:\s+units?)?)?", text, re.I)
    return bool(pick and _number_matches(pick[1], value))


def _mixture(q, choices):
    if not re.search(rf"\b{_ACID_STATE}\b", q, re.I) or re.search(_SEPARATE, q, re.I):
        return None
    if not re.search(r"\b(?:mix(?:ed|ing|ture)?|solution of|solutions.*combined|combining)\b", q, re.I):
        return None
    if not re.search(rf"\b(?:determine|calculate|compute|find|what is)\s+(?:the\s+)?{_ACID_STATE}\b", q, re.I):
        return None
    if re.search(r"\b(?:titr\w*|dilut\w*|buffer ratio|before|initial pH|what if)\b", q, re.I):
        return None
    matches = tuple(_LIQUID.finditer(q))
    if len(matches) < 2:
        return None
    if re.search(rf"(?<!\w){_N}\s*(?:[mk]?g|mmol|mol)\b", _LIQUID.sub("",q), re.I):
        # A separately specified mass or amount is not included by the
        # aliquot ledger. Matched concentrations have already been removed.
        return None
    # Compare the number of presented volumes/concentrations to that actually
    # consumed. Do not assume an unmatched solute or final volume is irrelevant.
    slices = re.findall(rf"(?<!\w){_N}\s*{_V}(?!\w)", q, re.I)
    concentrations = re.findall(rf"(?<!\w){_N}\s*{_C}(?!\w)", q, re.I)
    if len(slices) != len(matches) or len(concentrations) != len(matches):
        return None
    parts = tuple(map(_sample, matches))
    families = {_SPEC[x.name][0] for x in parts}
    c = _constants(q, families - {"anion", "cation"})
    if c is None:
        return None
    result = _equilibrium(parts, 0., c)
    if result is None:
        return None
    ph, trace = result
    i = _first_choice(choices, lambda t: _ph_match(t, ph))
    return None if i is None else (i, "aqueous_charge_balance_mixture", ph, None,
                                    ("mass and charge balance", *trace))


def _ph_pair_match(text, values):
    # Avoid loose extraction: a date, unit, or unwanted extra value is not a
    # vector component. A pH label on each coordinate may be present.
    text = text.strip().removeprefix("(").removesuffix(")").strip()
    parts = re.split(r"\s*(?:[,;]|\b(?:and|respectively)\b)\s*", text, flags=re.I)
    parts = [x for x in parts if x]
    if len(parts) != len(values):
        return False
    cleaned = [re.sub(r"^(?:pH\s*)?(?:at\s+(?:equivalence(?: point)?|\d+(?:\.\d+)?\s*%\s*(?:titration)?))\s*[:=]\s*", "", x, flags=re.I) for x in parts]
    return all(_ph_match(part, val) for part, val in zip(cleaned, values))


def _titration(q, choices):
    if not re.search(r"\btitrat\w*\b", q, re.I) or not re.search(rf"\b{_ACID_STATE}\b", q, re.I) or re.search(_SEPARATE, q, re.I):
        return None
    acid_matches = tuple(_LIQUID.finditer(q))
    if len(acid_matches) != 1:
        return None
    acid = _sample(acid_matches[0])
    family, fixed = _SPEC[acid.name]
    if fixed or family in {"anion", "cation"}:
        return None
    titrant = re.findall(rf"\btitrat\w{{0,6}}(?:\s+[^.!?]{{0,48}}?)?\s+(?:with|using)\s+({_N})\s*({_C})(?!\w)\s*(?:aqueous\s+)?({_S})(?![\w(+-])", q, re.I)
    if len(titrant) != 1:
        return None
    number, unit, name = titrant[0]
    name = name.casefold()
    if _SPEC[name][0] != "cation":
        return None
    concentration = _amount(number, unit, "concentration")
    waters = re.findall(rf"(?:with|add(?:ed)?\s+)\s*({_N})\s*({_V})\s*(?:of\s+)?(?:distilled\s+)?water\b", q, re.I)
    if len(waters) > 1 or re.search(r"\bdilut\w*\b", q, re.I) and not waters:
        return None
    water = _amount(*waters[0], "volume") if waters else 0.0
    fractions = []
    split = re.split(rf"\b{_ACID_STATE}\b", q, maxsplit=1, flags=re.I)[1]
    for m in re.finditer(rf"({_N})\s*%\s*(?:of\s+(?:(?:the\s+)?(?:equivalence|neutralization)(?:\s+point|\s+volume)?))?|(?:half[- ]equivalence(?:\s+point)?|equivalence\s*point|at\s+equivalence\b)", split, re.I):
        fractions.append(float(m[1])/100 if m[1] else (.5 if "half" in m[0].casefold() else 1.0))
    if not 1 <= len(fractions) <= 2 or len(set(fractions)) != len(fractions) or not all(0 <= x <= 3 for x in fractions):
        return None
    c = _constants(q, {family})
    if c is None:
        return None
    v_eq = acid.volume * acid.concentration / (concentration * _SPEC[name][1])
    values = []
    for f in fractions:
        samples = (acid, _Sample(name, f*v_eq, concentration))
        result = _equilibrium(samples, water, c)
        if result is None:
            return None
        values.append(result[0])
    if len(values) == 1:
        i = _first_choice(choices, lambda t: _ph_match(t, values[0]))
        value = values[0]
    else:
        i = _first_choice(choices, lambda t: _ph_pair_match(t, values))
        value = " then ".join(f"{v:.12g}" for v in values)
    return None if i is None else (i, "aqueous_mass_balance_titration", value, None,
                                    (f"stoichiometric equivalence={v_eq:.12g} L", "one acid and one titrant",
                                     "charge balance includes water and conjugate dissociation"))


class _Hydrocarbon:
    """A bounded acyclic graph assembled from a condensed structural formula."""
    def __init__(self):
        self.h = []
        self.bonds = []

    def atom(self, h):
        if len(self.h) >= 64:
            raise ValueError("too many atoms")
        self.h.append(h)
        return len(self.h) - 1

    def bond(self, a, b, order):
        self.bonds.append((a,b,order))

    def segment(self, tokens, level=0):
        if level > 5:
            raise ValueError("too much branch nesting")
        first = tail = None
        order = 1
        prefix = []
        while tokens and tokens[0] != ")":
            token = tokens.pop(0)
            if token in ("-", "=", "#", "≡"):
                if tail is None or order != 1 or not tokens or tokens[0] in {")", "(", "-", "=", "#", "≡"}:
                    raise ValueError("unattached bond")
                order = {"-": 1,"=": 2,"#": 3,"≡": 3}[token]
                continue
            elif token == "(":
                n0, b0 = len(self.h), len(self.bonds)
                start, end = self.segment(tokens, level+1)
                if not tokens or tokens.pop(0) != ")":
                    raise ValueError("unclosed group")
                count = int(tokens.pop(0)) if tokens and re.fullmatch(r"[1-9]\d?",tokens[0]) else 1
                if not 1 <= count <= 24:
                    raise ValueError("bad multiplicity")
                local_h = tuple(self.h[n0:])
                local_b = tuple(self.bonds[b0:])
                valence = dict.fromkeys(range(n0,len(self.h)),0)
                for a,b,o in local_b:
                    valence[a] += o
                    valence[b] += o
                slack = {a:4-self.h[a]-n for a,n in valence.items() if self.h[a]+n != 4}
                if any(k <= 0 for k in slack.values()):
                    raise ValueError("negative branch valence")
                one = len(slack)==1 and next(iter(slack.values()))==1
                two = (
                    start != end and slack=={start:1,end:1}
                    or start == end and slack=={start:2}
                )
                if not (one or two):
                    raise ValueError("ambiguous condensed fragment")
                replicas = [0]
                for _ in range(1,count):
                    offset = len(self.h)-n0
                    for h in local_h:
                        self.atom(h)
                    for a,b,o in local_b:
                        self.bond(a+offset,b+offset,o)
                    replicas.append(offset)
                if one:
                    site = next(iter(slack))
                    if tail is None:
                        prefix.extend(site+x for x in replicas)
                    else:
                        for offset in replicas:
                            self.bond(tail,site+offset,1)
                    continue
                for offset in replicas:
                    a,b = start+offset,end+offset
                    if tail is None:
                        first = a
                        for pre in prefix:
                            self.bond(a,pre,1)
                        prefix = []
                    else:
                        self.bond(tail,a,1)
                    tail = b
                continue
            else:
                atom = re.fullmatch(r"C(?:H([1-4])?)?",token)
                if not atom:
                    raise ValueError("unrecognized group")
                a = self.atom(int(atom[1] or 1) if "H" in token else 0)
                if first is None:
                    first = a
                    for pre in prefix:
                        self.bond(a,pre,1)
                    prefix = []
                else:
                    self.bond(tail,a,order)
                tail, order = a,1
        if first is None or tail is None or prefix or order != 1:
            raise ValueError("incomplete molecule")
        return first, tail

    @classmethod
    def counts(cls, formula):
        f = re.sub(r"\s+", "", formula)
        if not f or len(f) > 220:
            return None
        tokens = re.findall(r"C(?:H[1-4]?)?|[1-9]\d?|[-=≡#()]",f)
        if "".join(tokens) != f:
            return None
        graph = cls()
        graph.segment(tokens)
        if tokens or len(graph.bonds) != len(graph.h)-1 or len(graph.h) < 1:
            return None
        valences = graph.h.copy()
        for a,b,o in graph.bonds:
            valences[a] += o
            valences[b] += o
        if not all(n==4 for n in valences):
            return None
        return len(graph.h), sum(graph.h), Counter(o for _,_,o in graph.bonds)


_ENERGY_UNIT = r"(?:kJ|J|kcal)\s*(?:/\s*mol|\s*mol\s*\^?-1)"


def _factor_energy(unit):
    return {"kj":1., "j":.001, "kcal":4.184}[re.match(r"(kcal|kj|j)",unit.casefold())[0]]


def _thermochemistry(q, choices):
    m = re.search(
        r"\b(?:calculate|determine|compute|estimate|find|what is)\s+(?:the\s+)?(?:standard\s+)?"
        r"enthalpy of formation\s+(?:of|for)\s+([()CCH0-9#≡=\-\s]+?)(?=\s*[.,;?]|\s+given\b|\s+using\b)",
        q, re.I,
    )
    if not m or re.search(r"\b(?:liquid|aqueous|solid product|combustion enthalpy|enthalpy of combustion)\b",q,re.I):
        return None
    counts = _Hydrocarbon.counts(m[1])
    if not counts:
        return None
    carbons, hydrogens, bonds = counts
    atoms = re.findall(
        rf"\b(?:enthalpy|energy) of atomization of (?:solid\s+)?carbon\s*(?:=|is|:)\s*({_N})\s*({_ENERGY_UNIT})",
        q, re.I,
    )
    if len(atoms)!=1:
        return None
    ca = float(atoms[0][0])*_factor_energy(atoms[0][1])
    terms = {}
    for symbol, quantity, unit in re.findall(
        rf"\bbond\s+(?:enthalpy|energy)(?:\s+of)?\s*(H\s*-\s*H|C\s*[-=≡#]\s*[CH])\s*(?:=|is|:)\s*({_N})\s*({_ENERGY_UNIT})",
        q, re.I,
    ):
        key = re.sub(r"\s+","",symbol.upper()).replace("#","≡")
        value = float(quantity)*_factor_energy(unit)
        if not 0 < value <= 1e6 or key in terms:
            return None
        terms[key] = value
    if not (0 < ca<=1e6 and all(x in terms for x in ("H-H","C-H")) and
            all({1:"C-C",2:"C=C",3:"C≡C"}[order] in terms for order in bonds)):
        return None
    total = carbons*ca + hydrogens/2*terms["H-H"] - hydrogens*terms["C-H"] - sum(
        n*terms[{1:"C-C",2:"C=C",3:"C≡C"}[o]] for o,n in bonds.items())
    def test(text):
        pick = re.fullmatch(rf"({_N})(?:\s*({_ENERGY_UNIT}))?",text,re.I)
        if not pick:
            return False
        factor = _factor_energy(pick[2]) if pick[2] else 1.0
        return _number_matches(pick[1],total/factor)
    i = _first_choice(choices,test)
    if i is None:
        return None
    return (i,"hydrocarbon_formation_bond_graph",total,"kJ/mol",
            (f"formula=C{carbons}H{hydrogens}",f"bond order counts={dict(sorted(bonds.items()))}",
             "atomization of elemental reactants minus product bond energies"))


_HYDROXIDE = {"Mg": (24.305,2), "Ca": (40.078,2), "Fe": (55.845,3), "Zn": (65.38,2)}


def _option_fields(text, reverse):
    text = text.removeprefix("(").removesuffix(")").strip()
    volume = rf"(?:volume\s*(?:=|:|of)\s*)?({_N})\s*({_V})(?!\w)"
    ph = rf"(?:pH\s*(?:=|:|of)?\s*)?({_N})(?:\s*pH)?"
    connector = r"(?:\s*[,;/]\s*|\s+and\s+|\s+respectively\s+|\s+with\s+)"
    for order in (reverse, not reverse):
        pattern = ph + connector + volume if order else volume + connector + ph
        m = re.fullmatch(pattern,text,re.I)
        if m:
            return (m[2],m[3],m[1]) if order else (m[1],m[2],m[3])
    return None


def _number_interval(number):
    digits = Decimal(number)
    value = float(digits)
    exp = digits.as_tuple().exponent
    if not -45 <= exp <= 45 or not math.isfinite(value):
        raise ValueError("unsupported resolution")
    rounding = .500001 * 10**exp + 1e-12 * max(1.,abs(value))
    return value - rounding, value + rounding


def _dissolution(q, choices):
    ph_pos = re.search(r"\bpH\b",q,re.I)
    volume_pos = re.search(r"\b(?:minimum|least)\s+(?:amount|volume)\b",q,re.I)
    if not ph_pos or not volume_pos or not re.search(r"\bdissolv\w*\b",q,re.I):
        return None
    if re.search(r"\b(?:complexing|complexation|ligand|buffer|common ion|non-aqueous)\b",q,re.I):
        return None
    solute = re.findall(rf"({_N})\s*g\s+(?:of\s+)?(Mg|Ca|Fe|Zn)\s*\(\s*OH\s*\)\s*([23])\b", q)
    full_volume = re.findall(rf"(?:in\s+|(?:final|total)\s+volume\s*(?:is|=|of)\s*)({_N})\s*({_V})\s*(?=\b|$)", q,re.I)
    acid = re.findall(rf"({_N})\s*({_C})\s*(?:(?:monoprotic|monobasic)\s+strong\s+acid|HCl|HNO3|hydrochloric acid|nitric acid)\b", q,re.I)
    ksp = re.findall(rf"\bK\s*_?\s*sp\s*(?:=|is|:)\s*({_N})",q,re.I)
    if len(solute)!=1 or len(full_volume)!=1 or len(acid)!=1 or len(ksp)>1:
        return None
    mass, element, multiplicity=solute[0]
    element_mass, charge=_HYDROXIDE[element]
    if int(multiplicity)!=charge:
        return None
    final_v=_amount(*full_volume[0],"volume")
    concentration=_amount(*acid[0],"concentration")
    constants=_constants(q,set())
    if not constants:
        return None
    kw=constants[0]
    moles=float(mass)/(element_mass+charge*(15.999+1.008))
    if not 0 < moles < 1e5:
        return None
    reverse=ph_pos.start()<volume_pos.start()
    fields=[_option_fields(_canonical(c),reverse) for c in choices]
    if not all(fields):
        return None
    if ksp:
        solubility=float(ksp[0])
        if not 0<solubility<1:
            return None
        oh=(solubility*final_v/moles)**(1/charge)
        h=kw/oh
        ph=-math.log10(h)
        acid_v=(charge*moles+final_v*(h-oh))/concentration
        if acid_v<=0 or acid_v>final_v:
            return None
        hits=[i for i,(vol,u,p) in enumerate(fields) if _number_matches(p,ph)
              and _number_matches(vol,acid_v/_amount("1",u,"volume"))]
        trace=("ideal uncomplexed hydroxide solubility with stated Ksp","H+/OH- and cation/strong-acid charge conservation")
        law="solid_hydroxide_dissolution"
    else:
        hits=[]
        for i,(vol,u,p) in enumerate(fields):
            lower_ph,upper_ph=_number_interval(p)
            # In acid the dissolved metal is treated only as nonnegative
            # cations, not assumed to be fully unhydrolyzed. If another
            # candidate is outside this simplification we cannot eliminate it.
            if upper_ph>=4 or lower_ph<-1:
                return None
            lower_v,upper_v=_number_interval(vol)
            scale=_amount("1",u,"volume")
            if lower_v*scale>final_v or upper_v<0:
                continue
            lower_h,upper_h=10**-upper_ph,10**-lower_ph
            free_min=final_v*(lower_h-kw/lower_h)
            free_max=final_v*(upper_h-kw/upper_h)
            if concentration*upper_v*scale>=free_min and concentration*lower_v*scale<=free_max+charge*moles:
                hits.append(i)
        # This branch eliminates impossible offered combinations using only
        # a necessary charge condition. It does not infer Ksp or independently
        # prove the saturation threshold.
        trace=("option elimination by charge bounds","saturation threshold not inferred without Ksp")
        law="acid_dissolution_choice_feasibility"
    if len(hits)!=1:
        return None
    v,u,p=fields[hits[0]]
    return (hits[0],law,f"{v} {u}; pH {p}",None,trace)


def find_chemical(q, choices):
    """Return deterministic whole-candidate support for a recognized property."""
    if not isinstance(q,str) or len(q)>4000 or not 2<=len(choices)<=12 or any(
        not isinstance(c,str) or len(c)>600 for c in choices
    ):
        return ()
    q = _canonical(q)
    if re.search(r"\b(?:explosives?|weapons?|propellant|toxin|toxic gas|pathogen)\b",q,re.I):
        return ()
    results = []
    for solve in (_mixture,_titration,_thermochemistry,_dissolution):
        try:
            item = solve(q,choices)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError, ZeroDivisionError):
            item = None
        if item is not None:
            results.append(item)
    return tuple(results) if len({r[0] for r in results}) <= 1 else ()
