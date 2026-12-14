# SPDX-License-Identifier: Apache-2.0
"""Explicit inorganic formulae, charge conservation, and the stated orbital model."""

from dataclasses import dataclass
from fractions import Fraction
import math
import re


_ROWS = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og"
_ATOMIC = {symbol: i for i, symbol in enumerate(_ROWS.split(), 1)}
_D_ROWS = ("Sc Ti V Cr Mn Fe Co Ni Cu Zn", "Y Zr Nb Mo Tc Ru Rh Pd Ag Cd", "Lu Hf Ta W Re Os Ir Pt Au Hg")
_GROUP = {symbol: i for row in _D_ROWS for i, symbol in enumerate(row.split(), 3)}
_D_SHELL = {symbol: n for n, row in enumerate(_D_ROWS, 3) for symbol in row.split()}
_NAMES = dict(zip(
    "iron cobalt nickel copper zinc chromium manganese vanadium titanium zirconium palladium platinum silver gold aluminum aluminium calcium magnesium sodium potassium strontium barium".split(),
    "Fe Co Ni Cu Zn Cr Mn V Ti Zr Pd Pt Ag Au Al Al Ca Mg Na K Sr Ba".split(),
))
_BINARY_METALS = frozenset(_GROUP) | frozenset("Li Na K Rb Cs Mg Ca Sr Ba Al Ga Sn Pb".split())
_LIGAND = {
    "H2O": (0, {"H": 2, "O": 1}), "NH3": (0, {"N": 1, "H": 3}),
    "CO": (0, {"C": 1, "O": 1}), "OH": (-1, {"O": 1, "H": 1}),
    **{x: (-1, {x: 1}) for x in ("F", "Cl", "Br", "I")},
}
_ROMAN = dict(zip("I II III IV V VI VII VIII IX X".split(), range(1, 11)))
_MULTIPLICITY = dict(zip("singlet doublet triplet quartet quintet sextet septet".split(), range(1, 8)))
_SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉−", "0123456789-")
_CH = r"(?:[1-9][0-9]?\s*[+-]|[+-]\s*[1-9][0-9]?|[+-])"
_NUM = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:\s*/\s*[1-9]\d*)?"
_COMPLEX = re.compile(rf"\[\s*(?P<symbol>[A-Z][a-z]?)\s*(?P<ligands>[^\[\]]+)\]\s*(?:\^?\s*(?P<charge>{_CH}))?")
_ION = re.compile(rf"(?<![\w\[])\[?(?P<symbol>[A-Z][a-z]?)\]?\^?\s*(?P<charge>{_CH})(?![\w+-])")
_BINARY = re.compile(r"(?<![\w\[])\b(?P<m>[A-Z][a-z]?)(?P<n>[1-9]?)(?P<x>Cl|Br|F|I|O)(?P<k>[1-9]?)(?![\w+^\-])")
_TARGET_START = re.compile(r"\b(?:what\s+(?:is|are)|how many|find|determine|calculate|give|compute)\b", re.I)
_SCOPE_SWITCH = re.compile(r"\b(?:respectively|alternatively|whereas|before|after|instead|except|not|excluding|if|unless|mixture|replaced?|remove[ds]?|different|compared|versus|oxidized|reduced)\b", re.I)


@dataclass(frozen=True)
class _Complex:
    symbol: str
    charge: int
    ligands: tuple[tuple[str, int], ...]

    @property
    def donors(self):
        return sum(n for _, n in self.ligands)

    @property
    def ligand_charge(self):
        return sum(_LIGAND[name][0] * n for name, n in self.ligands)


def _surface(text):
    text = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+", lambda m: "^" + m[0].translate(_SUPER), text).translate(_SUB)
    text = re.sub(r"\\(?:mathrm|text|mathbf)\s*\{([^{}]*)\}", r"\1", text)
    text = re.sub(r"_\{([0-9]+)\}|_([0-9]+)", lambda m: m[1] or m[2], text)
    text = re.sub(r"\^\{([^{}]+)\}", r"^\1", text)
    text = re.sub(r"\\(?:left|right)\b|\\[()]|\$", "", text)
    # A first pass can leave formatted groups around a once-nested superscript.
    return re.sub(r"\\(?:mathrm|text|mathbf)\s*\{([^{}]*)\}", r"\1", text)


def _charge(spelling):
    if spelling is None:
        return 0
    s = re.sub(r"\s+", "", spelling)
    if re.fullmatch(_CH, s) is None:
        return None
    return (-1 if "-" in s else 1) * int(s.strip("+-") or "1")


def _parse_ligands(text):
    text = re.sub(r"\s+", "", text)
    items = []
    while text:
        m = re.match(r"\((H2O|NH3|CO|OH|F|Cl|Br|I)\)([1-9]\d?)?", text)
        if m is None:
            # Polyatomic ligands need parentheses before a multiplicity.
            m = re.match(r"(Cl|Br|F|I)([1-9]\d?)?", text)
        if m is None:
            m = re.match(r"(H2O|NH3|CO|OH)(?=[A-Z(]|$)()", text)
        if m is None:
            return None
        items.append((m[1], int(m[2] or 1)))
        text = text[m.end():]
    if not items or not 1 <= sum(n for _, n in items) <= 9:
        return None
    return tuple(items)


def _targets(text):
    clauses = list(_TARGET_START.finditer(text))
    if len(clauses) != 1:
        return None
    ask = text[clauses[0].start():]
    checks = {
        "oxidation": r"\boxidation\s+(?:state|number)\b",
        "d-count": r"\b(?:d[- ]electrons?|d[- ]electron\s+count|electrons?\s+(?:are\s+)?in\s+(?:the\s+)?(?:3d|4d|5d|d)[- ](?:subshell|orbitals?)|d[- ]electron\s+configuration)\b",
        "coordination": r"\bcoordination number\b",
        "valence": r"\b(?:valence[- ]electron\s+count|valence electrons?)\b",
        "unpaired": r"\bunpaired(?:\s+d)?[- ]electrons?\b",
        "magnetic": r"\b(?:magnetic moment|magnetic behaviour|magnetic behavior|paramagnetic|diamagnetic)\b",
        "multiplicity": r"\b(?:spin )?multiplicity\b",
        "electrons": r"\b(?:how many(?:\s+total)? electrons?|(?:total )?(?:electron count|number of electrons?))\b",
    }
    matched = tuple(name for name, pat in checks.items() if re.search(pat, ask, re.I))
    # The only intentional lexical overlap is with a more specific electron count.
    if "electrons" in matched and len(matched) == 2 and "valence" in matched:
        matched = ("valence",)
    if len(matched) != 1:
        return None
    return matched[0], ask


def _focal_matches(ask, symbol):
    # Explicit element names cannot silently turn into the complex's central ion.
    named = set()
    for m in re.finditer(r"\b(?:of|on|at|for)\s+(?:the\s+)?([A-Za-z]+)\b", ask):
        word = m[1]
        if word in _GROUP or word in _BINARY_METALS or word in {"O", "F", "Cl", "Br", "I"}:
            named.add(word)
        elif (lower := word.casefold()) in _NAMES:
            named.add(_NAMES[lower])
        elif lower in {"oxygen", "fluorine", "chlorine", "bromine", "iodine", "ligand"}:
            return False
    return not named or named == {symbol}


def _magnetism_mode(ask):
    if re.search(r"\bmagnetic moment\b", ask, re.I):
        return "moment" if re.search(r"\bspin[- ]only\b", ask, re.I) else None
    return "character"


def _unpaired(q, d, donors):
    low = bool(re.search(r"\blow[- ]spin\b", q, re.I))
    high = bool(re.search(r"\bhigh[- ]spin\b", q, re.I))
    octahedral = bool(re.search(r"\boctahedral\b", q, re.I))
    tetrahedral = bool(re.search(r"\btetrahedral\b", q, re.I))
    if low and high or octahedral and tetrahedral or re.search(r"\bsquare[- ]planar\b", q, re.I):
        return None
    if octahedral and donors == 6:
        t, e = min(6, d), max(0, d - 6)
        low_count, high_count = min(t, 6 - t) + min(e, 4 - e), min(d, 10 - d)
        if low:
            return low_count, "octahedral low spin"
        if high:
            return high_count, "octahedral high spin"
        if low_count == high_count:
            return low_count, "octahedral, independent of spin regime"
    if tetrahedral and donors == 4 and high and not low:
        return min(d, 10-d), "tetrahedral high spin"
    return None


def _from_complex(q, target, ask, spec):
    ox = spec.charge - spec.ligand_charge
    if not -5 <= ox <= 9:
        return None
    trail = (f"central-atom={spec.symbol}", f"complex-charge={spec.charge:+d}", f"ligand-charge={spec.ligand_charge:+d}",
             "bound-ligands=" + ",".join(f"{name}:{count}" for name, count in spec.ligands))
    if target == "oxidation":
        return "coordination_oxidation_state", Fraction(ox), None, trail
    if target == "coordination":
        return "coordination_donor_count", Fraction(spec.donors), None, trail
    if target == "electrons":
        e = _ATOMIC[spec.symbol] + sum(n * sum(_ATOMIC[el] * k for el, k in _LIGAND[name][1].items()) for name, n in spec.ligands) - spec.charge
        return "coordination_total_electrons", Fraction(e), "electron", trail
    d = _GROUP[spec.symbol] - ox
    if not 0 <= d <= 10:
        return None
    trail += (f"group={_GROUP[spec.symbol]}", f"d-count={d}")
    if target == "d-count":
        return "coordination_d_electron_count", Fraction(d), "electron", trail
    if target == "valence":
        return "coordination_ionic_valence_electron_count", Fraction(d + 2*spec.donors), "electron", trail
    occupancy = _unpaired(q, d, spec.donors)
    if occupancy is None:
        return None
    u, regime = occupancy
    trail += (regime, f"unpaired={u}")
    if target == "unpaired":
        return "crystal_field_unpaired_count", Fraction(u), "electron", trail
    if target == "multiplicity":
        return "crystal_field_spin_multiplicity", Fraction(u + 1), None, trail
    if target == "magnetic" and (mode := _magnetism_mode(ask)) is not None:
        if mode == "moment":
            return "crystal_field_spin_only_moment", math.sqrt(u * (u + 2)), "μB", trail
        return "crystal_field_magnetic_character", "paramagnetic" if u else "diamagnetic", None, trail
    return None


def _from_ion(target, symbol, charge):
    if not -7 <= charge <= 9 or not 0 <= _ATOMIC[symbol] - charge:
        return None
    trail = (f"element={symbol}", f"atomic-number={_ATOMIC[symbol]}", f"ionic-charge={charge:+d}")
    if target == "electrons":
        return "monatomic_ion_electron_count", Fraction(_ATOMIC[symbol] - charge), "electron", trail
    if target == "oxidation":
        return "monatomic_ion_oxidation_state", Fraction(charge), None, trail
    if target == "d-count" and symbol in _GROUP and 0 <= _GROUP[symbol] - charge <= 10:
        return "monatomic_ion_d_electron_count", Fraction(_GROUP[symbol] - charge), "electron", trail
    return None


def _from_binary(q, ask, row):
    metal, n, x, k = row["m"], int(row["n"] or 1), row["x"], int(row["k"] or 1)
    if x == "O" and (not re.search(r"\boxide\b", q, re.I) or re.search(r"\b(?:peroxide|superoxide|ozonide)\b", q, re.I)):
        return None
    xstate = -2 if x == "O" else -1
    value = Fraction(-k * xstate, n)
    if value.denominator != 1 and not re.search(r"\baverage\b", ask, re.I):
        return None
    if not 0 < value <= 9:
        return None
    trail = (f"metal={metal}:{n}", f"anion={x}:{k}", f"anion-oxidation={xstate:+d}", "neutral total charge")
    return "binary_compound_oxidation_state", value, None, trail


def _read_choice(text, target, unit, symbol):
    s = _surface(text).strip()
    if len(s) > 70:
        return None
    if target == "oxidation":
        roman = re.fullmatch(r"(?:" + re.escape(symbol) + r"\(\s*)?(I|II|III|IV|V|VI|VII|VIII|IX|X)\s*\)?", s)
        if roman and (s.isalpha() or s.endswith(")") and "(" in s):
            return Fraction(_ROMAN[roman[1]])
        reversed_sign = re.fullmatch(r"(\d{1,2})([+-])", s)
        if reversed_sign:
            return Fraction(_charge(s))
    if target == "d-count":
        d = re.fullmatch(r"\s*([345])?\s*d\s*\^?\s*(\d{1,2})", s, re.I)
        if d and (d[1] is None or int(d[1]) == _D_SHELL.get(symbol)):
            return Fraction(d[2])
    if target == "multiplicity" and s.casefold() in _MULTIPLICITY:
        return Fraction(_MULTIPLICITY[s.casefold()])
    if target == "magnetic" and unit is None:
        return s.casefold() if s.casefold() in {"diamagnetic", "paramagnetic"} else None
    suffix = {
        "magnetic": r"(?:\s*(?:μ\s*B|mu\s*B|B\.?M\.?|Bohr magnetons?))?",
        "d-count": r"(?:\s*(?:d[- ]electrons?|electrons?|e[−-]))?",
        "unpaired": r"(?:\s*(?:(?:unpaired\s+)?electrons?|e[−-]))?",
        "valence": r"(?:\s*(?:(?:valence\s+)?electrons?|e[−-]))?",
        "electrons": r"(?:\s*(?:electrons?|e[−-]))?",
        "coordination": r"(?:\s*(?:coordinate|ligands?|donors?))?",
    }.get(target, "")
    if unit == "μB":
        radical = re.fullmatch(rf"(?:√\s*(\d{{1,3}})|(?:\\?sqrt)\s*[({{]\s*(\d{{1,3}})\s*[)}}]){suffix}", s, re.I)
        if radical:
            return math.sqrt(int(radical[1] or radical[2])), 1e-10
    parsed = re.fullmatch(rf"({_NUM}){suffix}", s, re.I)
    if not parsed:
        return None
    try:
        canonical = re.sub(r"\s+", "", parsed[1])
        value = Fraction(canonical)
        if unit == "μB":
            places = len(canonical.split(".")[1]) if "." in canonical else 0
            return float(value), .5 * 10**-places if "/" not in canonical else 1e-10
        return value
    except (ValueError, ZeroDivisionError):
        return None


def find_structure_laws(question, choices):
    """Return one proved family/answer at most; it is never inferred from the choices."""
    q = _surface(question)
    mode = _targets(q)
    if mode is None or _SCOPE_SWITCH.search(q):
        return ()
    target, ask = mode
    matches = tuple(_COMPLEX.finditer(q))
    if len(matches) > 1:
        return ()
    if matches:
        m = matches[0]
        remainder = q[:m.start()] + " " + q[m.end():]
        if (m["symbol"] not in _GROUP or not _focal_matches(ask, m["symbol"]) or
                re.match(r"\s*[\d+^\-]", q[m.end():]) or _ION.search(remainder) or
                any(hit["m"] in _BINARY_METALS for hit in _BINARY.finditer(remainder)) or
                (ligands := _parse_ligands(m["ligands"])) is None):
            return ()
        symbol = m["symbol"]
        value = _from_complex(q, target, ask, _Complex(symbol, _charge(m["charge"]), ligands))
    else:
        ions = tuple(m for m in _ION.finditer(q) if m["symbol"] in _ATOMIC)
        binary = tuple(m for m in _BINARY.finditer(q) if m["m"] in _BINARY_METALS)
        if len(ions) == 1 and not binary and _focal_matches(ask, ions[0]["symbol"]):
            symbol = ions[0]["symbol"]
            value = _from_ion(target, symbol, _charge(ions[0]["charge"]))
        elif len(binary) == 1 and not ions and target == "oxidation" and _focal_matches(ask, binary[0]["m"]):
            symbol = binary[0]["m"]
            value = _from_binary(q, ask, binary[0])
        else:
            return ()
    if value is None:
        return ()
    law, quantity, unit, trail = value
    hits = []
    for i, option in enumerate(choices):
        parsed = _read_choice(option, target, unit, symbol)
        if parsed == quantity or (isinstance(parsed, tuple) and abs(parsed[0] - quantity) <= parsed[1]):
            hits.append(i)
    if len(hits) != 1:
        return ()
    canonical = float(quantity) if isinstance(quantity, Fraction) else quantity
    return ((hits[0], law, canonical, unit, trail),)
