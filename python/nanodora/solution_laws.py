# SPDX-License-Identifier: Apache-2.0
"""Concentration, dilution and buffer pH for explicitly bound aqueous states."""

from decimal import Decimal, InvalidOperation
import math
import re
from unicodedata import normalize


_NUM = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?"
_MOLAR = r"(?-i:M|mM|[μu]M)|(?:[mμu]?mol\s*(?:/\s*(?:[lL]|dm\^?3|m\^?3)|[·*]?\s*[lL]\s*\^?-1|per\s+lit(?:er|re)))"
_VOLUME = r"(?:[mμu]?[lL]|[cm]m\^?3|dm\^?3|lit(?:er|re)s?|millilit(?:er|re)s?|microlit(?:er|re)s?)"
_AMOUNT = r"(?:[mμu]?mol(?:es?)?)"
_MASS = r"(?:[mk]?g|grams?|milligrams?|kilograms?)"
_MOLAR_MASS = r"(?:[mk]?g\s*(?:/\s*mol|[·*]?\s*mol\s*\^?-1))"
_SUBSTANCE = r"[\w+−-]+(?:[ ]+[\w+−-]+){0,2}?"
_QUANTITY_END = r"(?!\s*(?:[/·*^]|per\b))(?=\s*(?:$|[,.;!?()]|(?:and|of|for|in|at|with)\b))"
_ASK = r"\b(?:what\s+is|find|calculate|determine|compute)\s+(?:the\s+)?"
_CONCENTRATION = r"(?:molar(?:\s+concentration|ity)|(?:molar\s+)?concentration)"
_LINK = r"\s*(?:=|:|of\b|is\b|was\b)\s*"
_EXCLUDED = r"\b(?:except|unless|instead|not|unknown\s+mixture|other\s+solution|separate\s+solution)\b"


def _canon(text):
    return re.sub(r"\s+", " ", normalize("NFKC", str(text)).replace("−", "-")).strip()


def _unit_factor(unit, dimension):
    raw = re.sub(r"\s+", "", unit).replace("·", "").replace("*", "").replace("^", "")
    key = raw.casefold()
    if dimension == "concentration":
        if raw in {"M", "mM", "uM", "μM"}:
            return {"M": 1, "mM": .001, "uM": 1e-6, "μM": 1e-6}[raw]
        m = re.fullmatch(r"([mμu]?)mol(?:/([ldm3]+)|l-1|perlit(?:er|re))", key)
        if m and (m[2] is None or m[2] in {"l", "dm3", "m3"}):
            return {"": 1, "m": .001, "μ": 1e-6, "u": 1e-6}[m[1]] * (.001 if m[2] == "m3" else 1)
        return None
    if dimension == "volume":
        return {"l": 1, "liters": 1, "liter": 1, "litres": 1, "litre": 1, "dm3": 1,
                "ml": .001, "cm3": .001, "milliliter": .001, "milliliters": .001,
                "millilitre": .001, "millilitres": .001, "μl": 1e-6, "ul": 1e-6, "mm3": 1e-6,
                "microliter": 1e-6, "microliters": 1e-6,
                "microlitre": 1e-6, "microlitres": 1e-6}.get(key)
    if dimension == "amount":
        m = re.fullmatch(r"([mμu]?)mol(?:es?)?", key)
        return {"": 1, "m": .001, "μ": 1e-6, "u": 1e-6}[m[1]] if m else None
    if dimension == "mass":
        return {"g": 1, "gram": 1, "grams": 1, "mg": .001, "kg": 1000,
                "milligram": .001, "milligrams": .001, "kilogram": 1000, "kilograms": 1000}.get(key)
    if dimension == "molar_mass":
        m = re.fullmatch(r"([mk]?)g(?:/mol|mol-1)", key)
        return {"": 1, "m": .001, "k": 1000}[m[1]] if m else None
    return None


def _quantity(number, unit, dimension):
    factor = _unit_factor(unit, dimension)
    if factor is None:
        return None
    value = float(number) * factor
    return value if math.isfinite(value) and value >= 0 else None


def _named(question, roles, unit, dimension):
    matches = re.findall(rf"\b(?:{roles}){_LINK}({_NUM})\s*({unit}){_QUANTITY_END}", question, re.I)
    return _quantity(*matches[0], dimension) if len(matches) == 1 else None


def _choice_index(choices, target, dimension):
    if not math.isfinite(target) or abs(target) > 1e30:
        return None
    hits = []
    for i, item in enumerate(choices):
        raw = _canon(item)
        if raw.startswith(r'\(') and raw.endswith(r'\)'):
            raw = raw[2:-2].strip()
        elif raw.startswith('$') and raw.endswith('$'):
            raw = raw[1:-1].strip()
        raw = re.sub(r"\\(?:mathrm|text)\{([^{}]+)\}", r"\1", raw)
        raw = re.sub(r"\s*\\times\s*10\s*\^\{?([+-]?\d+)\}?", r"e\1", raw)
        if dimension == "ph":
            match = re.fullmatch(rf"(?:pH(?:\s*(?:=|:)\s*|\s+))?({_NUM})(?:\s*pH(?:\s+units?)?)?", raw, re.I)
            factor = 1.
        else:
            match = re.fullmatch(rf"({_NUM})\s*({_MOLAR})", raw, re.I)
            factor = _unit_factor(match[2], "concentration") if match else None
        if match is None or factor is None or len(match[1]) > 40:
            continue
        try:
            exact = Decimal(match[1]); exponent = exact.as_tuple().exponent
            if not -60 <= exponent <= 60:
                continue
            value = float(exact) * factor
            if not math.isfinite(value):
                continue
            rounding = .500001 * 10. ** exponent * factor
        except (ValueError, OverflowError, InvalidOperation):
            continue
        if (value == 0) != (target == 0) or (value < 0) != (target < 0):
            continue
        if abs(value - target) <= rounding + 1e-13 * max(abs(value), abs(target), 1e-15):
            hits.append(i)
    return hits[0] if len(hits) == 1 else None


def _subject(raw):
    return re.sub(r"\b(?:the|an|a|aqueous|solute)\b", "", raw.casefold()).strip() or None


def _concentration_request(question):
    match = re.search(rf"{_ASK}(?:(initial|final|resulting)\s+)?{_CONCENTRATION}(?:\s+of\s+([^.!?;]+))?\s*[?.!]?\s*$", question, re.I)
    return (match.start(), match[1] and match[1].casefold(), match[2]) if match else None


def _same_requested(requested, name):
    if requested is None or _subject(requested) in {"solution", "resulting solution", "diluted solution"}:
        return True
    stated = re.sub(r"\s+in\s+the\s+(?:final\s+|diluted\s+|resulting\s+)?solution$", "", requested, flags=re.I)
    return _subject(stated) == _subject(name)


def _molarity(question):
    request = _concentration_request(question)
    if not request or request[1] == "initial":
        return None
    known = question[:request[0]].strip()
    if re.search(r"\b(?:dilut\w+|stock|initial|another|respectively|mixture|react\w*)\b", known, re.I):
        return None
    normal = re.fullmatch(
        rf"(?:A\s+|An\s+)?(?P<amount>{_NUM})\s*(?P<unit>{_AMOUNT}|{_MASS})\s+of\s+(?P<solute>{_SUBSTANCE})\s+"
        rf"(?:is|are|was|were)\s+(?:dissolved|dissolved in water|used)\s+"
        rf"(?:to\s+(?:make|prepare|yield|form|give)|and\s+(?:the\s+)?(?:final\s+)?(?:solution\s+)?volume\s+is)\s+"
        rf"(?P<volume>{_NUM})\s*(?P<volume_unit>{_VOLUME})(?:\s+of\s+(?:an?\s+)?(?:aqueous\s+)?solution)?\s*[.;]"
        rf"(?:\s*(?:(?P<mass_subject>{_SUBSTANCE})\s+has\s+a\s+|(?:the\s+|its\s+)?)molar\s+mass{_LINK}"
        rf"(?P<mm>{_NUM})\s*(?P<mm_unit>{_MOLAR_MASS})\s*[.;])?", known, re.I)
    if not normal:
        normal = re.fullmatch(
            rf"(?:An?\s+)?(?:aqueous\s+)?solution\s+of\s+(?P<solute>{_SUBSTANCE})\s+contains\s+"
            rf"(?P<amount>{_NUM})\s*(?P<unit>{_AMOUNT})\s+(?:of\s+(?:this\s+)?solute\s+)?"
            rf"in\s+(?P<volume>{_NUM})\s*(?P<volume_unit>{_VOLUME})\s+(?:of\s+)?(?:total\s+)?solution\s*[.;]", known, re.I)
    if not normal or not _same_requested(request[2], normal['solute']):
        return None
    groups = normal.groupdict()
    amount = _quantity(normal['amount'], normal['unit'], 'amount')
    vol = _quantity(normal['volume'], normal['volume_unit'], 'volume')
    if amount is None:
        if groups.get('mm') is None or (groups.get('mass_subject') and _subject(groups['mass_subject']) != _subject(normal['solute'])):
            return None
        mass = _quantity(normal['amount'], normal['unit'], 'mass')
        mm = _quantity(groups['mm'], groups['mm_unit'], 'molar_mass')
        if mass is None or not mm:
            return None
        amount = mass / mm
    if not amount or not vol:
        return None
    return ('solution_molarity', amount / vol, 'concentration', 'mol/L',
            (f"solute={normal['solute']}", f"n={amount:.12g} mol", f"solution volume={vol:.12g} L", 'C=n/V'))


def _dilution(question):
    request = _concentration_request(question)
    if not request or request[1] == "initial":
        return None
    known = question[:request[0]].strip()
    if re.search(r"\b(?:another|mixed|mixture|react\w*|evaporat\w*|serial|successive)\b", known, re.I):
        return None
    first = re.fullmatch(
        rf"(?:An?\s+)?(?P<initial_volume>{_NUM})\s*(?P<initial_unit>{_VOLUME})\s*"
        rf"(?:sample|aliquot|portion)?\s+of\s+(?:an?\s+)?(?P<initial_c>{_NUM})\s*(?P<c_unit>{_MOLAR})\s+"
        rf"(?:aqueous\s+)?(?P<solute>{_SUBSTANCE})\s+solution\s+(?:is|was)\s+diluted\s+"
        rf"(?:with\s+(?:pure\s+|distilled\s+)?water\s+)?(?:up\s+)?to\s+(?:(?:a\s+)?(?:final|total)\s+volume(?:\s+of)?\s+)?"
        rf"(?P<final_volume>{_NUM})\s*(?P<final_unit>{_VOLUME})(?:\s+with\s+(?:pure\s+|distilled\s+)?water)?\s*[.;]", known, re.I)
    if first:
        name = first['solute']
        c0 = _quantity(first['initial_c'], first['c_unit'], 'concentration')
        v0 = _quantity(first['initial_volume'], first['initial_unit'], 'volume')
        v1 = _quantity(first['final_volume'], first['final_unit'], 'volume')
    else:
        m = re.fullmatch(
            rf"An?\s+(?:aqueous\s+)?(?:stock\s+)?solution\s+of\s+(?P<solute>{_SUBSTANCE})\s+(?:has|contains)\s+"
            rf"(.+?)\s*[.;]\s*(?:It|The\s+solution)\s+(?:is|was)\s+diluted\s+with\s+(?:pure\s+|distilled\s+)?water\s+"
            rf"(?:up\s+)?to\s+(?:(?:a\s+)?(?:final|total)\s+volume(?:\s+of)?\s+)?"
            rf"(?P<final_volume>{_NUM})\s*(?P<final_unit>{_VOLUME})\s*[.;]", known, re.I)
        if not m:
            return None
        name = m['solute']
        concentration = r"(?:initial\s+|starting\s+)?(?:molar\s+)?(?:concentration|molarity)"
        volume = r"(?:initial\s+|starting\s+)?(?:solution\s+)?volume"
        c_descriptor = rf"(?:an?\s+|the\s+)?{concentration}{_LINK}{_NUM}\s*(?:{_MOLAR})"
        v_descriptor = rf"(?:an?\s+|the\s+)?{volume}{_LINK}{_NUM}\s*(?:{_VOLUME})"
        connector = r"(?:\s*,?\s+and\s+|\s*,\s*)"
        if not re.fullmatch(rf"(?:{c_descriptor}{connector}{v_descriptor}|{v_descriptor}{connector}{c_descriptor})", m[2].strip(), re.I):
            return None
        c0 = _named(m[2], concentration, _MOLAR, 'concentration')
        v0 = _named(m[2], volume, _VOLUME, 'volume')
        v1 = _quantity(m['final_volume'], m['final_unit'], 'volume')
    if not v0 or not v1 or not c0 or v1 < v0 or not _same_requested(request[2], name):
        return None
    return ('solution_dilution', c0 * (v0 / v1), 'concentration', 'mol/L',
            (f"solute={name}", f"C₁={c0:.12g} mol/L", f"V₁={v0:.12g} L", f"V₂={v1:.12g} L", 'same solute amount; C₁V₁=C₂V₂'))


def _ph_request(question):
    m = re.search(rf"{_ASK}pH\b(?:\s+of\s+(?:this|the)\s+(?:buffer|solution))?\s*[?.!]?\s*$", question, re.I)
    return question[:m.start()].strip() if m else None


def _buffer(question):
    known = _ph_request(question)
    if not known or len(re.findall(r"\bbuffer\b", known, re.I)) != 1:
        return None
    if re.search(r"\b(?:dilut\w+|added|add|neutraliz\w*|after|before|initial|another|second|respectively|activity coefficient|temperature\s+changes?)\b", known, re.I):
        return None
    # One solution and one acid/conjugate-base pair, named by roles rather than
    # independently looking for an acid and a base anywhere in the question.
    prefix = re.search(r"\b(?:aqueous\s+)?buffer(?:\s+solution)?\s+(?:contains|has|with|consists\s+of)\b", known, re.I)
    if not prefix:
        return None
    t_label = rf"{_NUM}\s*(?:°\s*[Cc]|[Kk]\b)"
    if not re.fullmatch(rf"(?:At\s+{t_label}\s*,?\s*)?(?:(?:the|an?)\s+)?", known[:prefix.start()], re.I):
        return None
    region = known[prefix.end():]
    role = re.search(
        rf"\b(?:a\s+)?(?:weak\s+)?(?:monoprotic\s+)?acid(?:\s+(?:HA|AH))?(?:\s+concentration|\s+amount)?{_LINK}"
        rf"({_NUM})\s*({_MOLAR}|{_AMOUNT}){_QUANTITY_END}\s*(?:,?\s+and|,)\s+"
        rf"(?:its\s+|the\s+)?conjugate\s+base(?:\s+(?:A-|A\^-))?(?:\s+concentration|\s+amount)?{_LINK}"
        rf"({_NUM})\s*({_MOLAR}|{_AMOUNT}){_QUANTITY_END}", region, re.I)
    if not role:
        role = re.search(
            rf"({_NUM})\s*({_MOLAR}|{_AMOUNT})\s+(?:of\s+)?(?:a\s+)?(?:weak\s+)?(?:monoprotic\s+)?acid"
            rf"(?:\s+(?:HA|AH))?\s*,?\s+and\s+({_NUM})\s*({_MOLAR}|{_AMOUNT})\s+(?:of\s+)?(?:its\s+|the\s+)?"
            rf"conjugate\s+base(?:\s+(?:A-|A\^-))?(?=\s*(?:[.;,]|$))", region, re.I)
    if not role or region[:role.start()].strip():
        return None
    pair = None
    for dimension in ('concentration', 'amount'):
        a = _quantity(role[1], role[2], dimension)
        b = _quantity(role[3], role[4], dimension)
        if a and b:
            pair = (a, b, dimension)
            break
    if pair is None:
        return None
    temperatures = re.findall(rf"({_NUM})\s*(?:°\s*[Cc]|[Kk]\b)", known)
    if len(temperatures) > 1:
        return None
    # A supplied equilibrium constant is usable only for this buffer state.
    # Bare pK and Kb are not substitutes for pKa and Ka.
    constant = re.fullmatch(
        rf"\s*(?:[.;,]\s*(?:and\s+)?|\band\s+)(?:for\s+(?:the|this)\s+acid\s*,\s*|the\s+)?"
        rf"(pK\s*_?\s*a|K\s*_?\s*a)(?:\s+of\s+(?:the|this)\s+acid)?{_LINK}({_NUM})"
        rf"(?:\s+at\s+{t_label})?\s*[.;]", region[role.end():], re.I)
    if not constant:
        return None
    name = constant[1]
    k = float(constant[2])
    if not math.isfinite(k) or not name.casefold().startswith('p') and k <= 0:
        return None
    pka = k if name.casefold().startswith('p') else -math.log10(k)
    a, b, dimension = pair
    change = math.log10(b) - math.log10(a)
    ph = pka + change
    # The ratio model is an acid/base buffer approximation, not a model for
    # near-exhausted components or conditions dominated by water alone.
    if not (-2 <= change <= 2 and 2 <= ph <= 12):
        return None
    if dimension == 'concentration' and min(a, b) < max(1e-4, 20 * 10. ** -ph):
        return None
    return ('aqueous_buffer_ph', ph, 'ph', None,
            (f"acid {dimension}={a:.12g}", f"conjugate base {dimension}={b:.12g}",
             f"pKa={pka:.12g}", 'same aqueous buffer state; ideal ratio approximation pH=pKa+log10(base/acid)'))


def find_solution_laws(question, choices):
    """Return supported solutions only when a complete choice has unique support."""
    text = _canon(question)
    if re.search(_EXCLUDED, text, re.I):
        return ()
    results = []
    for law in (_molarity, _dilution, _buffer):
        solved = law(text)
        if solved is None:
            continue
        name, value, dimension, unit, trace = solved
        index = _choice_index(choices, value, dimension)
        if index is not None:
            results.append((index, name, value, unit, trace))
    return tuple(results) if len({item[0] for item in results}) <= 1 else ()
