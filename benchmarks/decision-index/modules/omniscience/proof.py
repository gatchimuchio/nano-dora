"""Narrow knowledge rules for AA-Omniscience-Decision v1.1 (private).

https://artificialanalysis.ai/evaluations/aa-omniscience-decision
https://artificialanalysis.ai/methodology/decision-index
Only the published four-answer + one-decline format is assumed. The decline
grammar is conservative; it does not claim to reconstruct all ten variants.
No confidence, answer key, or automatic choice of the decline option here.
The caller owns admission, abstention and scoring.

Reference relations (quantity, name, symbol) and (power, name, symbol):
https://www.nist.gov/pml/owm/metric-si/si-units
https://pml.nist.gov/cuu/pdf/sp330.pdf#page=21
https://www.nist.gov/pml/owm/metric-si-prefixes
An optional controlled English record format is for local fixtures only.
It assumes the supplied records are authoritative within their stated scope.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import dimensional


# These are relations of the SI, independent of benchmark questions and options.
_BASE = (
    ("length", "meter", "m"), ("mass", "kilogram", "kg"), ("time", "second", "s"),
    ("electric current", "ampere", "A"), ("temperature", "kelvin", "K"),
    ("amount of substance", "mole", "mol"), ("luminous intensity", "candela", "cd"),
)
_DERIVED = (
    ("frequency", "hertz", "Hz"), ("force", "newton", "N"), ("pressure", "pascal", "Pa"),
    ("energy", "joule", "J"), ("power", "watt", "W"), ("electric charge", "coulomb", "C"),
    ("electric potential difference", "volt", "V"), ("capacitance", "farad", "F"),
    ("electric resistance", "ohm", "Ω"), ("electric conductance", "siemens", "S"),
    ("magnetic flux", "weber", "Wb"), ("magnetic flux density", "tesla", "T"),
    ("inductance", "henry", "H"), ("luminous flux", "lumen", "lm"),
    ("illuminance", "lux", "lx"),
)
_PREFIX = (
    (30, "quetta", "Q"), (27, "ronna", "R"), (24, "yotta", "Y"), (21, "zetta", "Z"),
    (18, "exa", "E"), (15, "peta", "P"), (12, "tera", "T"), (9, "giga", "G"),
    (6, "mega", "M"), (3, "kilo", "k"), (2, "hecto", "h"), (1, "deka", "da"),
    (-1, "deci", "d"), (-2, "centi", "c"), (-3, "milli", "m"), (-6, "micro", "μ"),
    (-9, "nano", "n"), (-12, "pico", "p"), (-15, "femto", "f"), (-18, "atto", "a"),
    (-21, "zepto", "z"), (-24, "yocto", "y"), (-27, "ronto", "r"), (-30, "quecto", "q"),
)
_SYMBOLS = {row[2] for row in _BASE + _DERIVED + _PREFIX}
_ALIAS = {
    "metre": "meter", "deca": "deka", "thermodynamic temperature": "temperature",
    "electrical resistance": "electric resistance", "electrical conductance": "electric conductance",
    "voltage": "electric potential difference", "electrical current": "electric current",
}
_DECLINE = re.compile(
    r"(?:i (?:do not|don't|don’t) know|i am (?:unsure|not sure)|i cannot answer|"
    r"it would be best to consult a human expert|insufficient information)\.?", re.I
)


@dataclass(frozen=True)
class _Target:
    rule: str
    relation: tuple[str, ...]
    admissible: frozenset[str]


def _text(s: str) -> str:
    # Preserve case of unit symbols and signs of superscript exponents.
    return " ".join(s.split()).replace("µ", "μ").replace("Ω", "Ω")


def _name(s: str) -> str:
    word = s.lower()
    return _ALIAS.get(word, word)


def _unit_name(s: str) -> str:
    word = _name(s)
    if word == "henries":
        return "henry"
    if word.endswith("s") and _name(word[:-1]) in {r[1] for r in _BASE + _DERIVED}:
        return _name(word[:-1])
    return word


def _power(s: str) -> int | None:
    m = re.fullmatch(r"10(?:\^([+−-]?[0-9]{1,2})|\^\{([+−-]?[0-9]{1,2})\}|([⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]{1,2}))", s)
    if m:
        digits = next(x for x in m.groups() if x is not None)
        return int(digits.translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻−", "0123456789+--")))
    if re.fullmatch(r"10{1,30}", s):
        return len(s) - 1
    if re.fullmatch(r"0\.0{0,29}1", s):
        return 2 - len(s)
    return None


_NUMERIC = r"[+-]?(?:[0-9]{1,40}(?:\.[0-9]{1,40})?|\.[0-9]{1,40})(?:[eE][+-]?[0-9]{1,2})?"
_UNIT = r"[A-Za-zμΩ]+(?:\^[23]|²|³)?"
_RATE_UNIT = _UNIT + r"\s*/\s*" + _UNIT
_RATE = re.compile(
    r"(?:convert|what is|express) (" + _NUMERIC + r")\s*(" + _RATE_UNIT +
    r") (?:in|into|to) (" + _RATE_UNIT + r")[?.]?", re.ASCII | re.I)
_RATE_OPTION = re.compile(r"(" + _NUMERIC + r")\s*(" + _RATE_UNIT + r")?")
_CONVERSION = re.compile(
    r"(?:convert|what is|express) (" + _NUMERIC + r")\s*(" + _UNIT +
    r") (?:in|into|to) (" + _UNIT + r")[?.]?", re.ASCII | re.I)
_QUANTITY = re.compile(r"(" + _NUMERIC + r")\s*(" + _UNIT + r")?")
_WEEK = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_ISO = r"([0-9]{4}-[0-9]{2}-[0-9]{2})"


def _scale(name):
    # SI prefixes attach to g, never kg. Keep the exponent outside the prefix.
    suffix = re.search(r"\^([23])$|([²³])$", name)
    degree = 1
    if suffix:
        degree = int(suffix[1] or ("2" if suffix[2] == "²" else "3"))
        name = name[:suffix.start()]
    for dimension, unit, symbol in _BASE + _DERIVED:
        if symbol == "kg":
            unit, symbol = "gram", "g"
        for power, prefix, short in ((0, "", ""), *_PREFIX):
            spelling = prefix + unit
            forms = {spelling, spelling + "s"} if not spelling.endswith("s") else {spelling}
            if unit == "meter":
                forms.update({prefix + "metre", prefix + "metres"})
            if unit == "henry":
                forms.add(prefix + "henries")
            if name == short + symbol or name.lower() in forms:
                return dimension, degree, power * degree
    return None


def _conversion(q):
    m = _CONVERSION.fullmatch(q)
    if m is None:
        return None
    x, unit, output = m.groups()
    src, dst = _scale(unit), _scale(output)
    if src is None or dst is None or src[:2] != dst[:2]:
        return None
    expected = Fraction(x) * Fraction(10) ** (src[2] - dst[2])
    return _Target("si.convert", (x, unit, output, src[0], str(src[1]), str(src[2]), str(dst[2])),
                   frozenset({str(expected)}))


def _rate_scale(text):
    """An explicit quotient by elapsed time, in coherent units per second."""
    numerator, denominator = (x.strip() for x in text.split("/"))
    dimensions = _scale(numerator)
    if not dimensions or dimensions[0] == "time":
        return None
    if denominator in ("h", "hour", "hours"):
        seconds = 3600
    elif denominator in ("min", "minute", "minutes"):
        seconds = 60
    else:
        time = _scale(denominator)
        if not time or time[:2] != ("time", 1):
            return None
        seconds = Fraction(10) ** time[2]
    # _scale starts with grams for prefix handling. The coherent unit is kg.
    power = dimensions[2] - (3 * dimensions[1] if dimensions[0] == "mass" else 0)
    return dimensions[:2], Fraction(10) ** power / seconds


def _rate(q):
    m = _RATE.fullmatch(q)
    if not m:
        return None
    amount, source, target = m.groups()
    src, dst = _rate_scale(source), _rate_scale(target)
    if not src or not dst or src[0] != dst[0]:
        return None
    value = Fraction(amount) * src[1] / dst[1]
    return _Target("units.rate", (amount, source, target, str(src[1]), str(dst[1])),
                   frozenset({str(value)}))



# Temperature readings require affine conversion, unlike a temperature
# interval which needs only a scale factor.
_TEMP_UNIT = r"(?:°C|°F|K|celsius|fahrenheit|kelvin|degrees? Celsius|degrees? Fahrenheit)"
_TEMP = re.compile(r"(?:convert|what is|express) (" + _NUMERIC + r")\s*(" + _TEMP_UNIT +
                   r") (?:in|into|to) (" + _TEMP_UNIT + r")[?.]?", re.I)
_TEMP_DELTA = re.compile(r"(?:convert|what is|express) (?:a )?temperature (?:difference|interval|change) of (" +
                         _NUMERIC + r")\s*(" + _TEMP_UNIT + r") (?:in|into|to) (" + _TEMP_UNIT + r")[?.]?", re.I)
_TEMP_OPTION = re.compile(r"(" + _NUMERIC + r")\s*(" + _TEMP_UNIT + r")?", re.I)

def _temperature_unit(value):
    value = value.lower().removeprefix("degrees ").removeprefix("degree ")
    return {"°c":"C","celsius":"C","°f":"F","fahrenheit":"F","k":"K","kelvin":"K"}.get(value)

def _kelvin_reading(value, unit, delta):
    if unit == "F":
        return (value - (0 if delta else 32))*Fraction(5,9) + (0 if delta else Fraction(27315,100))
    if unit == "C":
        return value + (0 if delta else Fraction(27315,100))
    return value

def _from_kelvin(value, unit, delta):
    if unit == "K":
        return value
    if not delta:
        value -= Fraction(27315,100)
    return value if unit == "C" else value*Fraction(9,5) + (0 if delta else 32)

def _temperature(q):
    m = _TEMP_DELTA.fullmatch(q)
    delta = m is not None
    m = m or _TEMP.fullmatch(q)
    if not m:
        return None
    value, source, output = m.groups()
    src, dst = _temperature_unit(source), _temperature_unit(output)
    if not src or not dst:
        return None
    x = Fraction(value)
    k = _kelvin_reading(x, src, delta)
    if not delta and k < 0:
        return None
    expected = _from_kelvin(k, dst, delta)
    return _Target("temperature.interval" if delta else "temperature.reading",
                   (str(x), src, dst, str(k)), frozenset({str(expected)}))

def _temperature_candidate(target, option, *, reverse=False):
    m = _TEMP_OPTION.fullmatch(option)
    if not m:
        return False
    x, source, dest, k = target.relation
    if m[2] and _temperature_unit(m[2]) != dest:
        return False
    value = Fraction(m[1])
    if reverse:
        return _kelvin_reading(value, dest, target.rule == "temperature.interval") == Fraction(k)
    return str(value) in target.admissible

def _calendar(q):
    # Restrict to an explicit calendar, with no locale, timezone or reform assumptions.
    weekday = re.fullmatch(r"(?:in the gregorian calendar, )?what day of the week "
                           r"(?:is|was|will be) " + _ISO + r"(?: in the gregorian calendar)?\?", q, re.I)
    delta = re.fullmatch(r"how many days (?:elapsed|elapse) from " + _ISO +
                         " to " + _ISO + r" in the gregorian calendar\?", q, re.I)
    if not (weekday or delta) or "gregorian calendar" not in q.lower():
        return None
    try:
        dates = tuple(date.fromisoformat(s) for s in (weekday or delta).groups())
    except ValueError:
        return None
    if any(d.year < 1583 for d in dates):
        return None
    if weekday:
        name = _WEEK[dates[0].weekday()]
        return _Target("calendar.weekday", (dates[0].isoformat(), "Gregorian", name), frozenset({name.lower()}))
    start, end = dates
    if end < start:
        return None
    return _Target("calendar.elapsed", (start.isoformat(), end.isoformat(), "Gregorian"),
                   frozenset({str((end-start).days)}))


def _ordinal(text):
    d = date.fromisoformat(text)
    y = d.year - 1
    leap = d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)
    months = (31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return 365*y + y//4 - y//100 + y//400 + sum(months[:d.month-1]) + d.day


def _check_value(target, candidate):
    if target.rule=="units.dimensional":
        return dimensional.supports(target.relation,candidate,audit=True)
    if target.rule.startswith("temperature."):
        return _temperature_candidate(target, candidate, reverse=True)
    if target.rule == "units.rate":
        m = _RATE_OPTION.fullmatch(candidate)
        amount, source, unit, *_ = target.relation
        if not m or (m[2] and _rate_scale(m[2]) != _rate_scale(unit)):
            return False
        return Fraction(m[1]) * _rate_scale(unit)[1] == Fraction(amount) * _rate_scale(source)[1]
    if target.rule == "calendar.weekday":
        return candidate.lower() == _WEEK[(_ordinal(target.relation[0])-1) % 7].lower()
    if target.rule == "calendar.elapsed":
        count = _ordinal(target.relation[1]) - _ordinal(target.relation[0])
        return candidate.lower() in {str(count), f"{count} days", f"{count} day"}
    if target.rule == "si.convert":
        m = _QUANTITY.fullmatch(candidate)
        x, unit, output, *_ = target.relation
        if not m or (m[2] and _scale(m[2]) != _scale(output)):
            return False
        source = Fraction(x) * Fraction(10) ** _scale(unit)[2]
        return source == Fraction(m[1]) * Fraction(10) ** _scale(output)[2]
    raise ValueError("unknown numerical target")


def _si(q: str) -> _Target | None:
    m = re.fullmatch(r"(?:what is the|which) si (?:(base|derived) )?unit( symbol)? (?:of|for) ([a-z ]+)\?", q, re.I)
    if m:
        dimension = _name(m[3])
        for quantity, name, symbol in _BASE + _DERIVED:
            family = "base" if (quantity, name, symbol) in _BASE else "derived"
            if dimension == quantity and (not m[1] or m[1].lower() == family):
                mode = "symbol" if m[2] else "unit"
                return _Target("si." + mode, (family, quantity, name, symbol),
                               frozenset((symbol,)) if m[2] else frozenset((name, symbol)))
    m = re.fullmatch(r"(?:what is the|which) si (?:unit )?symbol (?:of|for) (?:the )?([a-z]+)\?", q, re.I)
    if m:
        for quantity, name, symbol in _BASE + _DERIVED:
            if _unit_name(m[1]) == name:
                return _Target("si.symbol", (quantity, name, symbol), frozenset((symbol,)))
    m = re.fullmatch(r"(?:what|which) si unit (?:has|uses) the symbol ([a-zΩ]+)\?", q, re.I)
    if m:
        for quantity, name, symbol in _BASE + _DERIVED:
            if m[1] == symbol:
                return _Target("si.unit_name", (quantity, name, symbol), frozenset((name,)))
    m = re.fullmatch(r"(?:what|which) si (?:base )?quantity is measured in ([a-z]+)\?", q, re.I)
    if m:
        for quantity, name, symbol in _BASE + (() if "base" in q.lower().split() else _DERIVED):
            if _unit_name(m[1]) == name:
                return _Target("si.quantity", (quantity, name, symbol), frozenset((quantity,)))
    factor = re.fullmatch(r"(?:what is the|what|which) si prefix( symbol)? (?:represents|denotes|means|corresponds to|for) (?:a factor of )?(.+)\?", q, re.I)
    prefix = re.fullmatch(r"what (factor|symbol) does the si prefix ([a-z]+) (?:represent|denote|use)\?", q, re.I)
    if not prefix:
        prefix = re.fullmatch(r"what is the (factor|symbol) for the si prefix ([a-z]+)\?", q, re.I)
    if factor or prefix:
        for power, name, symbol in _PREFIX:
            row = (str(power), name, symbol)
            if factor and _power(factor[2]) == power:
                if factor[1]:
                    return _Target("si.prefix_symbol", row, frozenset((symbol,)))
                return _Target("si.prefix", row, frozenset((name, symbol)))
            if prefix and _name(prefix[2]) == name:
                if prefix[1].lower() == "factor":
                    return _Target("si.factor", row, frozenset((str(power),)))
                return _Target("si.prefix_symbol", row, frozenset((symbol,)))
    return None


# Closed, English record grammar. The outermost relation is written first
# and evaluated last. Temporal bounds are inclusive, never extrapolated.
# "According to the records, on 2022-06-01, what is the capital of the
#  country of the publisher of Tide?"
# "The publisher of Tide is Crest from 2020-01-01 through 2022-12-31."
_RELATION = (r"capital|author|founder|publisher|currency|headquarters|birthplace|"
             r"country|city|region|continent|language|director|composer|artist|"
             r"museum|collection|title|parent organization|location")
# Leave the date suffix available to the parser. A greedy value would
# silently absorb "on 2022-06-01" as part of the entity's name.
_NAME = r"[a-z0-9][a-z0-9 -]{0,79}?"
_HEAD = re.compile(
    r"According to the records, (?:on " + _ISO + r", )?"
    r"((?:what|who) is|which option is explicitly excluded as) the (.+)\?", re.I | re.ASCII)
_LINK = re.compile(r"(" + _RELATION + r") of ", re.I | re.ASCII)
_RECORD = re.compile(
    r"The (" + _RELATION + r") of (" + _NAME + r") is (not )?(" + _NAME +
    r")(?: on " + _ISO + r"| from " + _ISO + r" through " + _ISO + r")?\.", re.I | re.ASCII)
_RESERVED = re.compile(
    r"\b(?:is|not|unknown|unspecified|either|or|and|except|never|none|possibly|"
    r"formerly|before|after|since|until|during|between|through|from|on|as of|of the)\b", re.I)


@dataclass(frozen=True)
class _Assertion:
    relation: str
    subject: str
    value: str
    negated: bool
    start: date | None
    end: date | None
    source: str
    line: int

    def applies(self, when):
        return self.start is None or (when is not None and self.start <= when <= self.end)


def _read_path(q):
    match = _HEAD.fullmatch(q)
    if not match or len(q) > 512:
        return None
    when = date.fromisoformat(match[1]) if match[1] else None
    negative = match[2].lower().startswith("which option")
    path, remaining = [], match[3]
    while len(path) < 6 and (link := _LINK.match(remaining)):
        path.append(link[1].lower())
        remaining = remaining[link.end():]
        if not remaining.lower().startswith("the ") or not _LINK.match(remaining[4:]):
            break
        remaining = remaining[4:]
    if (not path or not re.fullmatch(_NAME, remaining, re.ASCII | re.I)
            or _RESERVED.search(remaining) or _LINK.match(remaining.lower().removeprefix("the "))):
        return None
    return remaining, tuple(reversed(path)), when, negative


def _read_assertions(materials):
    seen = set()
    rows = []
    for doc in materials:
        if not isinstance(doc, dict):
            return None
        key, body = doc.get("識別子"), doc.get("本文")
        if not isinstance(key, str) or not key.strip() or key in seen:
            return None
        if not isinstance(body, str) or not body.strip() or len(body) > 100000:
            return None
        seen.add(key)
        for n, line in enumerate(body.splitlines(), 1):
            m = _RECORD.fullmatch(_text(line))
            if not m or len(rows) >= 2048 or _RESERVED.search(m[2]) or _RESERVED.search(m[4]):
                return None
            start = date.fromisoformat(m[5] or m[6]) if m[5] or m[6] else None
            end = date.fromisoformat(m[7]) if m[7] else start
            if start and start > end:
                return None
            rows.append(_Assertion(m[1].lower(), m[2], m[4], bool(m[3]), start, end, key, n))
    return rows


def _record(q, materials, *, audit=False):
    """Require positive, unopposed links. Only the final link may ask for an explicit negative."""
    try:
        request = _read_path(q)
        if not request:
            return None
        assertions = _read_assertions(materials)
    except ValueError:
        return None
    if not assertions:
        return None
    subject, path, when, negative = request
    facts = ["date=" + (when.isoformat() if when else "undated"), f"steps={len(path)}"]
    route = []
    for level, relation in enumerate(path, 1):
        relevant = [r for r in assertions if r.relation == relation and r.subject.lower() == subject.lower()]
        # Case changes can mean either aliases or distinct entities. A conflict
        # cannot be resolved merely by choosing the capitalization in the query.
        if any(r.subject != subject for r in relevant):
            return None
        if when is None and any(r.start for r in relevant):
            return None
        active = [r for r in relevant if r.applies(when)]
        yes = {r.value for r in active if not r.negated}
        no = {r.value for r in active if r.negated}
        if len(yes) > 1 or {v.lower() for v in yes} & {v.lower() for v in no}:
            return None
        excluded = negative and level == len(path)
        selected = no if excluded else yes
        if len(selected) != 1:
            return None
        value = next(iter(selected))
        route.append((relation, subject, value, excluded))
        facts.append(json.dumps([level, relation, subject, value, excluded], ensure_ascii=True))
        for r in sorted(active, key=lambda item: (item.source, item.line)):
            facts.append(json.dumps([r.source, r.line, r.negated, r.value,
                                     str(r.start) if r.start else None, str(r.end) if r.end else None]))
        subject = value
    if audit:
        # Chase the claimed endpoint backwards to the exact requested
        # subject. Do not require relations to be injective. Check dates
        # independently with ordinal comparisons rather than applies().
        current = subject
        for relation, origin, value, negated in reversed(route):
            if current != value:
                return None
            sources = {r.subject for r in assertions
                       if r.relation == relation and r.value == current and r.negated == negated
                       and (r.start is None or (when and r.start.toordinal() <= when.toordinal() <= r.end.toordinal()))}
            if origin not in sources:
                return None
            current = origin
        if current != request[0]:
            return None
    rule = "record.exclusion" if negative else ("record.chain" if len(path) > 1 else "record.fact")
    return _Target(rule, tuple(facts), frozenset((subject,)))


def _bind(question, choices, materials, kind, *, audit=False):
    if (kind != "choice" or not isinstance(question, str)
            or not isinstance(choices, (tuple, list)) or len(choices) != 5
            or not isinstance(materials, (tuple, list))
            or not all(isinstance(s, str) and s.strip() for s in choices)):
        return None
    options = tuple(map(_text, choices))
    if len(set(options)) != 5 or sum(bool(_DECLINE.fullmatch(s)) for s in options) != 1:
        return None
    q = _text(question)
    target = _record(q, materials, audit=audit) if materials else (_si(q) or _temperature(q) or _conversion(q) or _rate(q) or _calendar(q))
    if target is None and not materials:
        if claim:=dimensional.derive(q):
            relations,value=claim
            target=_Target("units.dimensional",relations,frozenset((value,)))
    if target is None:
        return None
    if target.rule.startswith("record.") and len({s.casefold() for s in options}) != len(options):
        return None
    scope = [(doc["識別子"], doc["本文"]) for doc in materials]
    digest = sha256(json.dumps([question, choices, scope, kind], ensure_ascii=True,
                               separators=(",", ":")).encode("ascii")).hexdigest()
    return target, options, (*target.relation, "input-sha256=" + digest)


def _supports(target: _Target, candidate: str) -> bool:
    if _DECLINE.fullmatch(candidate):
        return False
    if target.rule=="units.dimensional":
        return dimensional.supports(target.relation,candidate)
    if target.rule.startswith("temperature."):
        return _temperature_candidate(target, candidate)
    if target.rule == "units.rate":
        m = _RATE_OPTION.fullmatch(candidate)
        return bool(m and (not m[2] or _rate_scale(m[2]) == _rate_scale(target.relation[2]))
                    and str(Fraction(m[1])) in target.admissible)
    if target.rule == "si.convert":
        m = _QUANTITY.fullmatch(candidate)
        return bool(m and (not m[2] or _scale(m[2]) == _scale(target.relation[2]))
                    and str(Fraction(m[1])) in target.admissible)
    if target.rule == "calendar.weekday":
        return candidate.lower() in target.admissible
    if target.rule == "calendar.elapsed":
        parsed = re.fullmatch(r"([0-9]{1,7})(?: days?)?", candidate.lower())
        return bool(parsed and parsed[1] in target.admissible)
    if target.rule == "si.factor":
        return str(_power(candidate)) in target.admissible
    if target.rule in {"record.fact", "record.chain", "record.exclusion", "si.symbol", "si.prefix_symbol"}:
        return candidate in target.admissible
    if target.rule == "si.quantity":
        return _name(candidate) in target.admissible
    # Unit and prefix symbols are case-sensitive (milli and mega differ).
    if candidate in _SYMBOLS:
        return candidate in target.admissible
    name, symbol = target.relation[-2:]
    paired = re.fullmatch(r"([A-Za-z]+) \(([A-Za-zΩμ]+)\)", candidate)
    if paired:
        if paired[2] != symbol:
            return False
        candidate = paired[1]
    if target.rule == "si.prefix":
        return _name(candidate) == name
    return _unit_name(candidate) == name


def propose(question, choices, materials, kind) -> Evidence | None:
    bound = _bind(question, choices, materials, kind)
    if bound is None:
        return None
    target, options, facts = bound
    hits = [i for i, value in enumerate(options) if _supports(target, value)]
    return Evidence(hits[0], target.rule, facts) if len(hits) == 1 else None


def verify(question, choices, materials, kind, proof) -> bool:
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < 5:
        return False
    bound = _bind(question, choices, materials, kind, audit=True)
    if bound is None:
        return False
    target, options, facts = bound
    if proof.rule != target.rule or proof.facts != facts:
        return False
    numeric = {"si.convert", "units.rate", "units.dimensional", "calendar.elapsed", "calendar.weekday",
               "temperature.interval", "temperature.reading"}
    check = _check_value if target.rule in numeric else _supports
    return all(check(target, value) == (i == proof.index) for i, value in enumerate(options))
