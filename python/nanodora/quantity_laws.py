# SPDX-License-Identifier: Apache-2.0
"""Bidirectional small quantity laws with exact SI arithmetic.

Numbers are not assigned to roles by position or units alone. A supported
single-subject statement must name each quantity and a single requested role.
The HDS compiler's quantity coordinates, when alignable, enrich the proof.
"""

from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
import math
import re
from unicodedata import normalize


# Dimension vector: mass, length, time, temperature, amount, current.
_DIMLESS = (0, 0, 0, 0, 0, 0)
_MASS = (1, 0, 0, 0, 0, 0)
_LENGTH = (0, 1, 0, 0, 0, 0)
_VOLUME = (0, 3, 0, 0, 0, 0)
_TEMPERATURE = (0, 0, 0, 1, 0, 0)
_AMOUNT = (0, 0, 0, 0, 1, 0)
_CURRENT = (0, 0, 0, 0, 0, 1)
_FREQUENCY = (0, 0, -1, 0, 0, 0)
_PRESSURE = (1, -1, -2, 0, 0, 0)
_ENERGY = (1, 2, -2, 0, 0, 0)
_VOLTAGE = (1, 2, -3, 0, 0, -1)
_RESISTANCE = (1, 2, -3, 0, 0, -2)
_DENSITY = (1, -3, 0, 0, 0, 0)
_SPEED = (0, 1, -1, 0, 0, 0)
_ACCELERATION = (0, 1, -2, 0, 0, 0)
_FORCE = (1, 1, -2, 0, 0, 0)
_SPRING_CONSTANT = (1, 0, -2, 0, 0, 0)


@dataclass(frozen=True)
class Unit:
    dimensions: tuple[int, ...]
    scale: Fraction
    offset: Fraction = Fraction(0)


_UNITS: dict[str, Unit] = {}
_WORDS: dict[str, str] = {}


def _unit(symbols, dimensions, multiplier=1, *, offset=0, words=()):
    unit = Unit(dimensions, Fraction(multiplier), Fraction(offset))
    for symbol in symbols:
        _UNITS[symbol] = unit
    for word in words:
        _WORDS[word] = symbols[0]


_unit(("kg",), _MASS, words=("kilogram", "kilograms"))
_unit(("g",), _MASS, "0.001", words=("gram", "grams"))
_unit(("mg",), _MASS, "0.000001")
_unit(("m",), _LENGTH, words=("meter", "meters", "metre", "metres"))
_unit(("cm",), _LENGTH, "0.01")
_unit(("mm",), _LENGTH, "0.001")
_unit(("km",), _LENGTH, 1000)
_unit(("um", "µm", "μm"), _LENGTH, "0.000001")
_unit(("nm",), _LENGTH, "0.000000001")
_unit(("Å",), _LENGTH, "0.0000000001", words=("angstrom", "angstroms"))
_unit(("L", "l"), _VOLUME, "0.001", words=("liter", "liters", "litre", "litres"))
_unit(("mL", "ml"), _VOLUME, "0.000001", words=("milliliter", "milliliters", "millilitre", "millilitres"))
_unit(("K",), _TEMPERATURE, words=("kelvin", "kelvins"))
_unit(("°C", "degC"), _TEMPERATURE, offset="273.15", words=("celsius", "degrees celsius"))
_unit(("°F", "degF"), _TEMPERATURE, Fraction(5, 9), offset=Fraction("459.67") * Fraction(5, 9), words=("fahrenheit", "degrees fahrenheit"))
_unit(("mol",), _AMOUNT, words=("mole", "moles"))
_unit(("mmol",), _AMOUNT, "0.001")
_unit(("A",), _CURRENT, words=("ampere", "amperes", "amp", "amps"))
_unit(("mA",), _CURRENT, "0.001")
_unit(("uA", "µA", "μA"), _CURRENT, "0.000001")
_unit(("Pa",), _PRESSURE, words=("pascal", "pascals"))
_unit(("kPa",), _PRESSURE, 1000)
_unit(("MPa",), _PRESSURE, 1000000)
_unit(("atm",), _PRESSURE, 101325, words=("atmosphere", "atmospheres"))
_unit(("bar",), _PRESSURE, 100000)
_unit(("torr", "Torr"), _PRESSURE, Fraction(101325, 760))
_unit(("Hz",), _FREQUENCY, words=("hertz",))
_unit(("kHz",), _FREQUENCY, 10 ** 3)
_unit(("MHz",), _FREQUENCY, 10 ** 6)
_unit(("GHz",), _FREQUENCY, 10 ** 9)
_unit(("THz",), _FREQUENCY, 10 ** 12)
_unit(("PHz",), _FREQUENCY, 10 ** 15)
_unit(("s",), (0, 0, 1, 0, 0, 0), words=("second", "seconds"))
_unit(("min",), (0, 0, 1, 0, 0, 0), 60, words=("minute", "minutes"))
_unit(("h",), (0, 0, 1, 0, 0, 0), 3600, words=("hour", "hours"))
_unit(("W",), (1, 2, -3, 0, 0, 0), words=("watt", "watts"))
_unit(("kW",), (1, 2, -3, 0, 0, 0), 1000)
_unit(("J",), _ENERGY, words=("joule", "joules"))
_unit(("kJ",), _ENERGY, 1000)
_unit(("eV",), _ENERGY, "1.602176634e-19", words=("electronvolt", "electronvolts", "electron volt", "electron volts"))
_unit(("keV",), _ENERGY, "1.602176634e-16")
_unit(("MeV",), _ENERGY, "1.602176634e-13")
_unit(("V",), _VOLTAGE, words=("volt", "volts"))
_unit(("mV",), _VOLTAGE, "0.001")
_unit(("N",), _FORCE, words=("newton", "newtons"))
_unit(("kN",), _FORCE, 1000)
_unit(("Ω",), _RESISTANCE, words=("ohm", "ohms"))
_unit(("kΩ",), _RESISTANCE, 1000, words=("kilohm", "kilohms", "kiloohm", "kiloohms"))
_unit(("MΩ",), _RESISTANCE, 1000000, words=("megohm", "megohms"))


_SUPER = str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹", "-+0123456789")


def _unit_value(raw: str) -> Unit | None:
    raw = re.sub(r"[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m[0].translate(_SUPER), raw)
    unit = normalize("NFKC", raw).strip().replace("−", "-").replace("·", "*")
    if unit.casefold() in _WORDS:
        return _UNITS[_WORDS[unit.casefold()]]
    if unit in _UNITS:
        return _UNITS[unit]
    unit = re.sub(r"\s*([*/])\s*", r"\1", unit)
    # After a single slash the remaining product is a denominator. Mixed
    # explicit multiplication after a slash is refused to avoid ambiguity.
    if len(unit) > 48 or not unit or ("/" in unit and "*" in unit):
        return None
    dims, value, side = [0] * len(_DIMLESS), Fraction(1), 1
    parts = re.split(r"([*/]|\s+)", unit)
    if any(not part for part in parts) or len(parts) > 11:
        return None
    for i, part in enumerate(parts):
        if i % 2:
            if part == "/":
                side = -1
            continue
        m = re.fullmatch(r"(1|[A-Za-zµμΩ°Å]+)(?:\^?([+-]?\d{1,2}))?", part)
        if m is None:
            return None
        if m[1] == "1" and i == 0 and m[2] is None:
            continue
        atom = _UNITS.get(m[1])
        power = side * int(m[2] or 1)
        if atom is None or atom.offset or abs(power) > 8:
            return None
        dims = [previous + power * dim for previous, dim in zip(dims, atom.dimensions)]
        value *= atom.scale ** power
    return Unit(tuple(dims), value)


_REAL = r"[-+−]?(?:\d+(?:\.\d+)?|\.\d+)"
_NUMBER = rf"{_REAL}(?:(?:\s*[×xX*]\s*10\s*\^\s*(?:\{{[-+−]?\d{{1,3}}\}}|[-+−]?\d{{1,3}}))|(?:[eE][-+−]?\d{{1,3}})|(?:\s*/\s*\d+))?"
_QTY = re.compile(rf"(?P<number>{_NUMBER})\s*(?P<unit>[^\d\s].*|1/[A-Za-z]+)?\s*\Z")


def _number(raw: str) -> tuple[Fraction, Fraction]:
    if len(raw) > 64:
        raise ValueError("quantity too long")
    text = raw.replace("−", "-").replace(" ", "")
    if "/" in text:
        a, b = text.split("/")
        return Fraction(a) / Fraction(b), Fraction(0)
    text = re.sub(r"[×xX*]10\^\{?([-+]?\d{1,3})\}?", r"e\1", text)
    value, _, raw_exp = text.casefold().partition("e")
    exp = int(raw_exp or 0)
    if abs(exp) > 100:
        raise ValueError("scientific exponent outside domain")
    decimals = len(value.partition(".")[2])
    return Fraction(value) * Fraction(10) ** exp, Fraction(10) ** (exp-decimals) / 2


@dataclass(frozen=True)
class Role:
    dimensions: tuple[int, ...]
    names: tuple[str, ...]
    si: str


@dataclass(frozen=True)
class Family:
    header: str
    subjects: str
    roles: dict[str, Role]
    equations: tuple[tuple[str, Fraction, dict[str, int]], ...]


_PHOTON_ENERGY = Role(_ENERGY, ("photon energy", "energy", "E"), "J")
_PHOTON_FREQUENCY = Role(_FREQUENCY, ("photon frequency", "frequency", "ν", "f"), "Hz")
_PHOTON_WAVELENGTH = Role(_LENGTH, ("vacuum wavelength", "photon wavelength", "wavelength", "λ"), "m")
_C = Fraction(299792458)
_H = Fraction("6.62607015e-34")
_VELOCITY = Role(_SPEED, ("speed", "v"), "m/s")
_ACCEL = Role(_ACCELERATION, ("acceleration", "centripetal acceleration", "a"), "m/s^2")
_OBJECT_MASS = Role(_MASS, ("mass", "m"), "kg")
_KINETIC = Role(_ENERGY, ("kinetic energy", "kinetic energy of translation", "K"), "J")


_FAMILIES = (
    Family(r"(?:(?:an?|the) )?ideal gas(?: sample)?", r"(?:ideal )?gas(?: sample)?|sample",
           {"p": Role(_PRESSURE, ("absolute pressure", "pressure", "P"), "Pa"),
            "v": Role(_VOLUME, ("volume", "V"), "m^3"),
            "n": Role(_AMOUNT, ("amount of substance", "amount", "number of moles", "moles", "n"), "mol"),
            "t": Role(_TEMPERATURE, ("absolute temperature", "temperature", "T"), "K")},
           (("ideal_gas_equation", Fraction("8.31446261815324"), {"p":1,"v":1,"n":-1,"t":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:(?:free|vacuum) photon|photon in (?:a )?vacuum)", r"(?:free |vacuum )?photon",
           {"e":_PHOTON_ENERGY, "f":_PHOTON_FREQUENCY, "w":_PHOTON_WAVELENGTH},
           (("planck_energy_frequency", _H, {"e":1,"f":-1}),
            ("planck_energy_vacuum_wavelength", _H*_C, {"e":1,"w":1}),
            ("wave_speed_in_vacuum", _C, {"f":1,"w":1}))),
    Family(r"(?:(?:an?|the) )?photon", r"photon",
           {"e":_PHOTON_ENERGY, "f":_PHOTON_FREQUENCY},
           (("planck_energy_frequency", _H, {"e":1,"f":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:(?:ideal|ohmic) resistor|resistor obeying ohm's law)", r"(?:(?:ideal|ohmic) )?resistor",
           {"u": Role(_VOLTAGE, ("potential difference", "voltage drop", "voltage", "U", "V"), "V"),
            "i": Role(_CURRENT, ("electric current", "current", "I"), "A"),
            "r": Role(_RESISTANCE, ("resistance", "R"), "Ω")},
           (("ohm_law", Fraction(1), {"u":1,"i":-1,"r":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:homogeneous|uniform) (?:material|sample|block|solid)", r"(?:(?:homogeneous|uniform) )?(?:material|sample|block|solid)",
           {"rho": Role(_DENSITY, ("mass density", "density", "ρ"), "kg/m^3"),
            "m": Role(_MASS, ("mass", "m"), "kg"),
            "v": Role(_VOLUME, ("volume", "V"), "m^3")},
           (("mass_density_relation", Fraction(1), {"rho":1,"v":1,"m":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:nonrelativistic|classical) (?:object|body|cart|particle)",
           r"(?:(?:nonrelativistic|classical) )?(?:object|body|cart|particle)",
           {"e":_KINETIC, "m":_OBJECT_MASS, "v":_VELOCITY},
           (("classical_translational_energy", Fraction(1,2), {"e":1,"m":-1,"v":-2}),)),
    Family(r"(?:(?:an?|the) )?(?:body|cart|object|motor) in uniform circular motion",
           r"(?:body|cart|object|motor)",
           {"a":_ACCEL, "v":_VELOCITY, "r":Role(_LENGTH, ("radius", "orbital radius", "r"), "m")},
           (("centripetal_acceleration", Fraction(1), {"a":1,"v":-2,"r":1}),)),
    Family(r"(?:(?:an?|the) )?(?:ideal|linear|hookean) spring",r"(?:(?:ideal|linear|hookean) )?spring",
           {"e":Role(_ENERGY, ("elastic energy", "elastic potential energy", "U"), "J"),
            "k":Role(_SPRING_CONSTANT, ("spring constant", "stiffness", "k"), "N/m"),
            "x":Role(_LENGTH, ("extension", "displacement magnitude", "compression", "x"), "m")},
           (("linear_spring_energy", Fraction(1,2), {"e":1,"k":-1,"x":-2}),)),
    Family(r"(?:(?:an?|the) )?(?:constant mass|constant-mass) (?:object|body|cart|particle)", r"(?:object|body|cart|particle)",
           {"f":Role(_FORCE, ("net force", "force", "F"), "N"), "m":_OBJECT_MASS, "a":_ACCEL},
           (("newton_second_law", Fraction(1), {"f":1,"m":-1,"a":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:steady DC|direct current) (?:circuit|load)", r"(?:circuit|load)",
           {"p":Role((1,2,-3,0,0,0), ("electric power", "power", "P"), "W"),
            "u":Role(_VOLTAGE, ("potential difference", "voltage", "U", "V"), "V"),
            "i":Role(_CURRENT, ("electric current", "current", "I"), "A")},
           (("steady_electrical_power", Fraction(1), {"p":1,"u":-1,"i":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:homogeneous|well-mixed) solution", r"(?:(?:homogeneous|well-mixed) )?solution",
           {"c":Role((0,-3,0,0,1,0), ("molar concentration", "concentration", "C"), "mol/m^3"),
            "n":Role(_AMOUNT, ("amount of solute", "amount", "moles", "n"), "mol"),
            "v":Role(_VOLUME, ("solution volume", "volume", "V"), "m^3")},
           (("molar_concentration_definition", Fraction(1), {"c":1,"v":1,"n":-1}),)),
    Family(r"(?:(?:an?|the) )?(?:periodic oscillator|periodic signal)", r"(?:oscillator|signal)",
           {"f":Role(_FREQUENCY, ("frequency", "f"), "Hz"),
            "t":Role((0,0,1,0,0,0), ("period", "T"), "s")},
           (("frequency_period_reciprocal", Fraction(1), {"f":1,"t":1}),)),
    Family(r"(?:(?:an?|the) )?(?:monochromatic|sinusoidal) (?:sound )?wave",
           r"(?:(?:monochromatic|sinusoidal|sound) )?wave",
           {"v":Role(_SPEED, ("phase speed", "wave speed", "v"), "m/s"),
            "f":Role(_FREQUENCY, ("frequency", "f"), "Hz"),
            "w":Role(_LENGTH, ("wavelength", "λ"), "m")},
           (("phase_speed_relation", Fraction(1), {"v":1,"f":-1,"w":-1}),)),
)


def _resolve_role(role_text, roles):
    return next((r for r, role in roles.items()
                 if any(role_text.casefold() == name.casefold() for name in role.names)), None)


_ASK = re.compile(r"\b(?:what\s+(?:is|are)|find|calculate|determine|compute)\s+", re.IGNORECASE)
_SPLIT_VALUES = re.compile(r"\s*(?:,\s*(?:and\s+)?|;\s*|\s+and\s+)\s*", re.IGNORECASE)


def _target(text, family):
    target = re.sub(r"^(?:the\s+|its\s+)", "", text, flags=re.IGNORECASE)
    role_name, sep, unit_name = target.partition(" in ")
    role_name = re.sub(rf"\s+(?:of|across|through)\s+the\s+(?:{family.subjects})\Z", "", role_name, flags=re.IGNORECASE)
    role = _resolve_role(role_name, family.roles)
    if role is None:
        return None
    named_unit = _unit_value(unit_name) if sep else None
    if sep and (named_unit is None or named_unit.dimensions != family.roles[role].dimensions):
        return None
    return role, named_unit


def _parse_assignment(value_text, begin, family):
    names = sorted((name for role in family.roles.values() for name in role.names), key=len, reverse=True)
    alternatives = "|".join(re.escape(name) for name in names)
    role_m = re.match(rf"\s*(?:(?:a|an|the|its)\s+)?(?P<role>{alternatives})(?=\s|=|:)"
                      rf"(?:\s*(?:=|:)\s*|\s+(?:(?:of|is)\s+)?)", value_text, re.IGNORECASE)
    if role_m is None:
        return None
    rest = value_text[role_m.end():].rstrip()
    m = _QTY.fullmatch(rest)
    if m is None or not m["unit"]:
        return None
    role_name = _resolve_role(role_m["role"], family.roles)
    unit = _unit_value(m["unit"])
    if unit is None or unit.dimensions != family.roles[role_name].dimensions:
        return None
    raw, _ = _number(m["number"])
    value = raw * unit.scale + unit.offset
    if value <= 0:
        return None
    return role_name, value, (raw, unit), (begin + role_m.start("role"), begin + len(value_text.rstrip()))


def _given(text, family):
    hdr = re.match(rf"\s*(?:(?:for|given)\s+)?(?:{family.header})\s*"
                   rf"(?:\s+(?:has|with|whose|having|at|of|where)\s+|\s*[:,]\s*)", text, re.IGNORECASE)
    if hdr is None:
        return None
    start = hdr.end()
    entries = {}
    for end, next_ in (*( (m.start(),m.end()) for m in _SPLIT_VALUES.finditer(text, start)), (len(text),len(text))):
        item = _parse_assignment(text[start:end], start, family)
        if item is None or item[0] in entries:
            return None
        role, value, spelling, span = item
        entries[role] = value, spelling, span
        start = next_
    return entries


def _candidates(choices, target, default_unit, spec):
    found = []
    for idx, text in enumerate(choices):
        text = text.strip()
        if (text.startswith("$") and text.endswith("$")) or (text.startswith("\\(") and text.endswith("\\)")):
            text = text[1:-1] if text.startswith("$") else text[2:-2]
        m = _QTY.fullmatch(text)
        if m is None:
            continue
        unit = _unit_value(m["unit"]) if m["unit"] else default_unit
        if unit is None or unit.dimensions != spec.dimensions:
            continue
        try:
            number, rounding = _number(m["number"])
        except (ArithmeticError, ValueError):
            continue
        candidate = number * unit.scale + unit.offset
        # Digits determine rounding tolerance, capped at 2% once in the
        # requested dimension. A nearby incompatible quantity is not support.
        tolerance = min(rounding * unit.scale, abs(target) / 50)
        if abs(candidate - target) <= max(tolerance, abs(target) / 10**8):
            found.append(idx)
    return found


def _ir_ids(kernel, spelling):
    contract = getattr(kernel, "数量計算契約", None)
    raw, unit = spelling
    ids = []
    for row in getattr(contract, "問い数量", ()):
        if len(row.単位) != 1:
            continue
        try:
            if _unit_value(row.単位[0]) == unit and _number(row.値)[0] == raw:
                ids.append(row.座標ID)
        except (ValueError, ArithmeticError):
            continue
    return ":" + ids[0] if len(ids) == 1 else ""


def _isolate_power(value, exponent):
    if exponent in (1, -1):
        return value ** exponent, "exact"
    if exponent not in (2, -2) or value <= 0:
        raise ValueError("unsupported power domain")
    radicand = value if exponent == 2 else 1/value
    a, b = math.isqrt(radicand.numerator), math.isqrt(radicand.denominator)
    if a*a == radicand.numerator and b*b == radicand.denominator:
        return Fraction(a,b), "exact"
    with localcontext() as ctx:
        ctx.prec = 45
        return Fraction((Decimal(radicand.numerator)/Decimal(radicand.denominator)).sqrt()), "45-digit sqrt"


@dataclass(frozen=True)
class QuantityObservation:
    law: str
    value: Fraction
    target: Role
    display_unit: Unit | None
    trace: tuple[str, ...]


def quantity_observations(kernel, question: str) -> tuple[QuantityObservation, ...]:
    """Compute a physical value from the bound question, without any choices."""
    if len(question) > 4096 or getattr(getattr(kernel, "意味IR", None), "原文", None) != question:
        return ()
    try:
        return _finite_law_observations(kernel, question)
    except (ValueError, ArithmeticError):
        return ()


def _finite_law_observations(kernel, q):
    # One-to-one substitutions preserve original character offsets.
    surface = q.replace("’", "'").replace("\n", " ").replace("\r", " ").replace("\u00a0", " ")
    questions = tuple(_ASK.finditer(surface))
    if len(questions) != 1:
        return ()
    ask = questions[0]
    text = surface[:ask.start()].rstrip(" .?!;,:\t")
    request = surface[ask.end():].strip(" .?!\r\n\t")
    for family in _FAMILIES:
        givens = _given(text, family)
        desired = _target(request, family) if givens else None
        if desired is None or desired[0] in givens:
            continue
        wanted, unit = desired
        hit = []
        inconsistent = False
        for law, constant, powers in family.equations:
            known = Fraction(1)
            needed = set(powers) - {wanted}
            if not needed <= givens.keys():
                continue
            for role in needed:
                known *= givens[role][0] ** powers[role]
            if wanted not in powers:
                if abs(known / constant - 1) > Fraction(1, 200):
                    inconsistent = True
                continue
            actual, check = _isolate_power(constant / known, powers[wanted])
            if actual <= 0 or abs(known * actual ** powers[wanted] / constant - 1) > Fraction(1,10**40):
                continue
            hit.append((actual, law, sorted(needed), check))
        if inconsistent or not hit or any(abs(value / hit[0][0] - 1) > Fraction(1, 200) for value, _, _, _ in hit):
            continue
        results = []
        for actual, law, needed, check in hit:
            trace = tuple(f"{name}={givens[name][0]} {family.roles[name].si}@{givens[name][2][0]}:{givens[name][2][1]}"
                          + _ir_ids(kernel, givens[name][1]) for name in needed)
            results.append(QuantityObservation(law, actual, family.roles[wanted], unit,
                            (*trace, f"solved={wanted}", f"inverse_substitution={check}")))
        return tuple(results)
    return ()


def _finite_law_entries(kernel, q, choices):
    # Legacy compatibility adapter. The mathematical operation above never
    # sees choices; matching is a separate relation.
    results = []
    for obs in quantity_observations(kernel, q):
        matches = _candidates(choices, obs.value, obs.display_unit, obs.target)
        if len(matches) != 1:
            return ()
        results.append((matches[0], obs.law, float(obs.value), obs.target.si, obs.trace))
    return tuple(results) if results and len({r[0] for r in results}) == 1 else ()


def find_quantity_laws(kernel, question: str, choices: tuple[str, ...]) -> tuple[tuple[int, str, float, str | None, tuple[str, ...]], ...]:
    """Produce a candidate with an explicit law, bound givens and SI proof."""
    if len(question) > 4096 or len(choices) < 2 or any(len(c) > 256 for c in choices):
        return ()
    if getattr(getattr(kernel, "意味IR", None), "原文", None) != question:
        return ()
    try:
        return _finite_law_entries(kernel, question, choices)
    except (ValueError, ArithmeticError):
        return ()
