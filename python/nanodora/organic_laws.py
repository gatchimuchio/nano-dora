# SPDX-License-Identifier: Apache-2.0
"""Bounded structural and composition inference, with explicit target binding."""

from fractions import Fraction as F
from itertools import product
from math import ceil, floor, gcd, prod
import re
from unicodedata import normalize


_ELEMENTS = {
    'C': ('carbon', '12.011', 12), 'H': ('hydrogen', '1.008', 1),
    'N': ('nitrogen', '14.007', 14), 'O': ('oxygen', '15.999', 16),
    'F': ('fluorine', '18.998403163', 19), 'Cl': ('chlorine', '35.45', 35),
    'Br': ('bromine', '79.904', 79), 'I': ('iodine', '126.90447', 127),
    'S': ('sulfur', '32.06', 32), 'P': ('phosphorus', '30.973761998', 31),
    'Si': ('silicon', '28.085', 28), 'B': ('boron', '10.81', 11),
}
_NAME_TO_SYMBOL = {name: symbol for symbol, (name, _mass, _nominal) in _ELEMENTS.items()}
_NAME_TO_SYMBOL['sulphur'] = 'S'
_ATOMIC_MASSES = {symbol: F(mass) for symbol, (_name, mass, _nominal) in _ELEMENTS.items()}
_COMMON_DBE = frozenset(('C', 'H', 'N', 'O', 'F', 'Cl', 'Br', 'I'))
_COMPOUND = r'(?:compound|substance|molecule|sample)'
_FORMULA = r'[A-Z][A-Za-z0-9()]+'
_FORMULA_PART = re.compile(r'([A-Z][a-z]?)([1-9][0-9]{0,2})?|([()])([1-9][0-9]{0,2})?')
_DNUM = r'(?:[0-9]{1,4}(?:\.[0-9]{1,6})?|\.[0-9]{1,6})'
_ASK = r'(?:(?:calculate|find|determine|give|state)\s+(?:(?:the|its)\s+)?|what\s+is\s+(?:(?:the|its)\s+)?)'
_DBE = r'(?:degrees?\s+of\s+unsaturation|hydrogen\s+deficiency\s+index|index\s+of\s+hydrogen\s+deficiency|double[ -]bond\s+equivalents?|DBE|IHD)'
_NOMINAL = r'(?:nominal\s+(?:molecular\s+)?mass|nominal\s+molecular\s+weight)'
_FORM_PREFIX = rf'(?:(?:an?|the)\s+(?:organic\s+)?{_COMPOUND}\s+with\s+(?:(?:the|a)\s+)?)?(?:(?:molecular\s+)?formula\s*[:=]?\s+)?'
_EXCLUSION = re.compile(r'\b(?:radicals?|cations?|anions?|ions?|charged|isotop(?:e|ically|ic)|mixtures?|excluding|except|unless|instead|average)\b', re.I)


def _text(value):
    value = normalize('NFKC', value).translate(str.maketrans({'−': '-', '–': '-', '’': "'"}))
    value = value.replace(r'\(', '').replace(r'\)', '').replace('$', '')
    value = re.sub(r'_(?:\{([0-9]{1,3})\}|([0-9]{1,3})(?![0-9]))', lambda m: m[1] or m[2], value)
    value = re.sub(r'\\(?:ce|mathrm)\s*\{([A-Za-z0-9()]+)\}', r'\1', value)
    return ' '.join(value.split()).strip()


def _counts(text):
    if not isinstance(text, str) or not 0 < len(text) <= 90:
        return None
    value = _text(text)
    if re.fullmatch(r'[A-Z][A-Za-z0-9()]*', value) is None:
        return None
    stack = [{}]
    at = 0
    while at < len(value):
        match = _FORMULA_PART.match(value, at)
        if match is None:
            return None
        at = match.end()
        symbol, raw_count, parenthesis, raw_multiple = match.groups()
        if symbol is not None:
            if symbol not in _ELEMENTS:
                return None
            stack[-1][symbol] = stack[-1].get(symbol, 0) + (int(raw_count) if raw_count else 1)
        elif parenthesis == '(':
            if len(stack) >= 4 or raw_multiple:
                return None
            stack.append({})
        else:
            if len(stack) < 2 or not stack[-1]:
                return None
            child = stack.pop()
            for name, count in child.items():
                stack[-1][name] = stack[-1].get(name, 0) + count * (int(raw_multiple) if raw_multiple else 1)
    return stack[0] if len(stack) == 1 and 0 < sum(stack[0].values()) <= 256 else None


def _hill(counts):
    tail = sorted(set(counts) - ({'C', 'H'} if 'C' in counts else set()))
    order = [symbol for symbol in ('C', 'H') if symbol in counts and 'C' in counts] + tail
    return ''.join(symbol + (str(counts[symbol]) if counts[symbol] != 1 else '') for symbol in order)


def _formula_target(question, term):
    front = (
        rf'{_ASK}(?:{term})\s+(?:of|for|in)\s+{_FORM_PREFIX}(?P<form>(?-i:{_FORMULA}))',
        rf'how\s+many\s+(?:{term})\s+(?:are\s+(?:there\s+)?(?:in|for)|does)\s+'
        rf'{_FORM_PREFIX}(?P<form>(?-i:{_FORMULA}))(?:\s+have)?',
    )
    fact = (
        rf'(?:an?|the)\s+(?:organic\s+)?{_COMPOUND}\s+(?:has|with)\s+(?:(?:the|a)\s+)?'
        rf'(?:molecular\s+)?formula\s*[:=]?\s+(?P<form>(?-i:{_FORMULA}))'
    )
    patterns = (*front, rf'{fact}\s*[.;,:]\s*{_ASK}(?:{term})',
                rf'given\s+(?:(?:the\s+)?(?:molecular\s+)?formula\s+)?'
                rf'(?P<form>(?-i:{_FORMULA}))[;,]\s*{_ASK}(?:{term})')
    for pattern in patterns:
        match = re.fullmatch(pattern, question, re.I)
        if match:
            return _counts(match['form'])
    return None


def _number_choice(text, answer, term, unit):
    if not isinstance(text, str):
        return False
    match = re.fullmatch(rf'(?:(?:{term})\s*[:=]\s*)?(?P<n>{_DNUM})(?:\s*(?:{unit}))?', _text(text), flags=re.I)
    return match is not None and F(match['n']) == answer


def _unique(choices, match):
    hits = [index for index, choice in enumerate(choices) if match(choice)]
    return hits[0] if len(hits) == 1 else None


def _structure(question, choices):
    dbe = _formula_target(question, _DBE)
    if dbe is not None and 'C' in dbe and set(dbe) <= _COMMON_DBE:
        halogens = sum(dbe.get(symbol, 0) for symbol in ('F', 'Cl', 'Br', 'I'))
        twice = 2 * dbe['C'] + 2 + dbe.get('N', 0) - dbe.get('H', 0) - halogens
        if twice >= 0 and twice % 2 == 0:
            value = twice // 2
            index = _unique(choices, lambda c: _number_choice(c, value, _DBE, _DBE))
            if index is not None:
                return index, 'organic_unsaturation_index', float(value), None, (
                    'formula=' + _hill(dbe), 'model=neutral_closed_shell_common_valence',
                    '2*DBE=2*C+2+N-H-X', f'halogens={halogens}',
                )
    nominal = _formula_target(question, _NOMINAL)
    if nominal is not None:
        value = sum(_ELEMENTS[symbol][2] * count for symbol, count in nominal.items())
        index = _unique(choices, lambda c: _number_choice(c, value, _NOMINAL, r'Da|u|amu|g\s*/\s*mol'))
        if index is not None:
            return index, 'chemistry_nominal_molecular_mass', float(value), 'Da', (
                'formula=' + _hill(nominal), 'convention=nominal_mass_per_element',
            )
    return None


def _rounded_decimal(string):
    center = F(string)
    places = len(string.split('.')[-1]) if '.' in string else 0
    half = F(1, 2 * 10 ** places)
    return center - half, center + half


_MASS_UNIT = r'(?:g\s*/\s*mol|g\s*[·*]?\s*mol\s*(?:\^\s*)?-\s*1)'
_MASS_CLAUSE = re.compile(
    rf'(?:(?:its|the)\s+)?molar\s+mass\s*(?:is|=|:|of)\s*({_DNUM})\s*{_MASS_UNIT}|'
    rf'it\s+has\s+(?:a\s+)?molar\s+mass\s+of\s*({_DNUM})\s*{_MASS_UNIT}', re.I,
)
_FORM_ASK = rf'{_ASK}(?P<mode>empirical|molecular)\s+formula(?:\s+of\s+(?:the|this)\s+{_COMPOUND})?'
_LIST_SOURCE = re.compile(
    rf'(?:(?:an?|the)\s+(?:organic\s+)?{_COMPOUND}\s+'
    rf'(?:contains|consists\s+of|has\s+(?:(?:the\s+)?(?:following\s+)?mass\s+composition\s*:\s*)?)|'
    rf'(?:the\s+)?(?:mass\s+percent(?:age)?\s+composition|mass\s+composition)\s*(?:is|:)?)\s+(?P<list>.+)',
    re.I,
)
_PERCENT_CLAUSE = re.compile(rf'\s*(?:(?P<first>{_DNUM})\s*%\s*(?P<tail>[A-Za-z]+)|'
                             rf'(?P<head>[A-Za-z]+)\s*(?:is|=|:)?\s*(?P<last>{_DNUM})\s*%)\s*')


def _sentences(value):
    return re.split(r'(?<!\d)\.(?=\s)|\.(?=\s+[A-Za-z])|\s*;\s*', value)


def _composition_target(question):
    items = _sentences(question)
    if not 2 <= len(items) <= 3:
        return None
    target = re.fullmatch(_FORM_ASK, items[-1].strip(), re.I)
    if target is None:
        return None
    mass = None
    composition = None
    for sentence in items[:-1]:
        if mm := _MASS_CLAUSE.fullmatch(sentence.strip()):
            if mass is not None:
                return None
            mass = _rounded_decimal(mm[1] or mm[2])
            continue
        source = _LIST_SOURCE.fullmatch(sentence.strip())
        if composition is not None or source is None:
            return None
        contents = source['list']
        front_mass = re.match(r'^\s*(?:\(by\s+mass\)|by\s+mass)\s*[:;,]?\s*', contents, re.I)
        if front_mass:
            contents = contents[front_mass.end():]
        has_mass = re.search(r'\s*(?:\(by\s+mass\)|by\s+mass)\s*(?=$|[,])', contents, re.I)
        if has_mass:
            contents = re.sub(r'\s*(?:\(by\s+mass\)|by\s+mass)\s*(?=$|[,])', '', contents, flags=re.I)
        elif not front_mass and not re.search(r'mass\s+(?:percent(?:age)?\s+)?composition', sentence, re.I):
            return None
        segments = re.split(r'\s*,\s*(?:and\s+)?|\s+and\s+', contents, flags=re.I)
        if not 2 <= len(segments) <= 6:
            return None
        composition = {}
        for segment in segments:
            pct = _PERCENT_CLAUSE.fullmatch(segment)
            if pct is None:
                return None
            token = pct['head'] or pct['tail']
            symbol = token if token in _ELEMENTS else _NAME_TO_SYMBOL.get(token.lower())
            if symbol is None or symbol in composition:
                return None
            bounds = _rounded_decimal(pct['first'] or pct['last'])
            if not 0 < bounds[0] < bounds[1] <= 100:
                return None
            composition[symbol] = bounds
    if composition is None or not sum(lo for lo, _ in composition.values()) <= 100 <= sum(hi for _, hi in composition.values()):
        return None
    mode = target['mode'].lower()
    if mass is not None and not 0 < mass[0] < mass[1]:
        return None
    if mode == 'molecular' and mass is None:
        return None
    return mode, composition, mass


def _balance(counts, composition, mm):
    masses = {key: count * _ATOMIC_MASSES[key] for key, count in counts.items()}
    total = sum(masses.values())
    return (mm is None or mm[0] <= total <= mm[1]) and all(
        lo <= 100 * masses[symbol] / total <= hi for symbol, (lo, hi) in composition.items()
    )


def _molecular(composition, mm):
    terms = []
    for symbol, (lo, hi) in composition.items():
        weight = _ATOMIC_MASSES[symbol]
        low = max(1, ceil(mm[0] * lo / (100 * weight)))
        high = min(256, floor(mm[1] * hi / (100 * weight)))
        terms.append(range(low, high + 1))
    if prod(map(len, terms)) > 256:
        return None
    hits = [dict(zip(composition, counts)) for counts in product(*terms) if sum(counts) <= 256 and
            _balance(dict(zip(composition, counts)), composition, mm)]
    return hits[0] if len(hits) == 1 else None


def _empirical(composition):
    # Enumerate primitive positive integer vectors under measured decimal intervals.
    # With no molar mass, only a unique smallest formula warrants a proposal.
    indexes = sorted(composition, key=lambda key: sum(composition[key]) / _ATOMIC_MASSES[key])
    ref = indexes[0]
    ref_lo, ref_hi = composition[ref]
    ref_mass = _ATOMIC_MASSES[ref]
    best = None
    hits = []
    for anchor in range(1, 41):
        if best is not None and anchor + len(indexes) - 1 > best:
            break
        terms = [(anchor,)]
        for symbol in indexes[1:]:
            lo, hi = composition[symbol]
            unit = _ATOMIC_MASSES[symbol]
            lower = max(1, ceil(anchor * lo * ref_mass / (ref_hi * unit)))
            upper = min(128, floor(anchor * hi * ref_mass / (ref_lo * unit)))
            terms.append(range(lower, upper + 1))
        if prod(map(len, terms)) > 300:
            return None
        for counts in product(*terms):
            size = sum(counts)
            if size > 128 or (best is not None and size > best) or gcd(*counts) != 1:
                continue
            formula = dict(zip(indexes, counts))
            if not _balance(formula, composition, None):
                continue
            if best is None or size < best:
                hits = []
                best = size
            hits.append(formula)
    return hits[0] if len(hits) == 1 else None


def _composition(question, choices):
    scope = _composition_target(question)
    if scope is None:
        return None
    mode, composition, mass = scope
    fully_scaled = _molecular(composition, mass) if mass is not None else None
    if mass is not None and fully_scaled is None:
        return None
    if mode == 'empirical' and fully_scaled is not None:
        reduce_by = gcd(*fully_scaled.values())
        formula = {key: count // reduce_by for key, count in fully_scaled.items()}
    else:
        formula = fully_scaled if fully_scaled is not None else _empirical(composition)
    if formula is None:
        return None
    index = _unique(choices, lambda c: _counts(c) == formula)
    if index is None:
        return None
    trace = ('mass_balance=all_elements_within_stated_rounding', 'formula=' + _hill(formula))
    if mass is not None:
        trace += ('molar_mass=within_stated_rounding', 'gross_formula=' + _hill(fully_scaled))
    return index, 'organic_' + mode + '_formula_from_composition', _hill(formula), None, trace


def find_organic_laws(question, choices) -> tuple[tuple[int, str, float | str, str | None, tuple[str, ...]], ...]:
    if not isinstance(question, str) or not 0 < len(question) <= 720:
        return ()
    if not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26:
        return ()
    text = _text(question).rstrip('?.!').strip()
    if _EXCLUSION.search(text):
        return ()
    results = tuple(answer for adapter in (_structure, _composition) if (answer := adapter(text, choices)) is not None)
    return results if len(results) == 1 else ()
