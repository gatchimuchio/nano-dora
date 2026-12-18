# SPDX-License-Identifier: Apache-2.0
"""Elementary quantitative comparisons with exact units and place values.

Keep the unit of a requested quantity through to candidate comparison. Use
closest-value selection only for explicitly requested estimates, and reject
ties, including equivalent representations of the same number.
"""
from __future__ import annotations

from fractions import Fraction as F
import math
import re

from mmlu_algebra import _number, _poly, _op

_N = r"(?:\d{1,14}(?:\.\d{1,12})?|\.\d{1,12})"
_BAD = (ArithmeticError, ValueError, KeyError, IndexError, TypeError)
_UNITS = {
    "s": ("s", 1), "second": ("s", 1), "minute": ("s", 60), "hour": ("s", 3600),
    "day": ("s", 86400), "week": ("s", 604800),
    "inch": ("in", 1), "in": ("in", 1), "foot": ("in", 12), "ft": ("in", 12),
    "yard": ("in", 36), "mile": ("in", 63360), "mi": ("in", 63360),
    "ounce": ("oz", 1), "oz": ("oz", 1), "pound": ("oz", 16), "lb": ("oz", 16),
    "cup": ("cup", 1), "pint": ("cup", 2), "quart": ("cup", 4),
    "qt": ("cup", 4), "gallon": ("cup", 16), "gal": ("cup", 16),
    "l": ("ml", 1000), "liter": ("ml", 1000), "cl": ("ml", 10), "ml": ("ml", 1),
    "mm": ("mm", 1), "cm": ("mm", 10), "centimeter": ("mm", 10),
    "meter": ("mm", 1000), "m": ("mm", 1000), "km": ("mm", 1000000),
    "$": ("cent", 100), "dollar": ("cent", 100), "cent": ("cent", 1)
}
_PLACES = {
    "thousandth": F(1, 1000), "hundredth": F(1, 100), "tenth": F(1, 10),
    "one-tenth": F(1, 10), "whole number": 1, "integer": 1, "ten": 10,
    "hundred": 100, "thousand": 1000, "ten thousand": 10000, "million": 1000000
}
_PLACE = "(?:" + "|".join(sorted(_PLACES, key=len, reverse=True)) + r"|\d+)"


def _clean(s):
    s = " ".join(s.lower().split()).replace("−", "-").replace("–", "-").replace("—", "-")
    s = s.replace("whatis ", "what is ").replace("lengthis ", "length is ").replace("manyfeet ", "many feet ")
    return re.sub(r"(?<![\d,])\d{1,3}(?:,\d{3})+(?!\d|,\d)",
                  lambda m: m[0].replace(",", ""), s).rstrip(".?")


def _unit(word):
    unit = {"s": "s", "feet": "foot", "inches": "inch", "boxes": "box"}.get(word, word.removesuffix("s"))
    return _UNITS.get(unit, (unit, 1))


def _quantity(s, unit):
    s = s.removeprefix("about ")
    if not s:
        raise ValueError
    if s.startswith("$"):
        s = s[1:] + " dollar"
    if re.fullmatch(rf"[+-]?{_N}(?: (?:and \d+ )?over \d+|/\d+)?", s):
        return _number(s)
    # Mixed units, for example hours and minutes.
    dim, scale = _unit(unit)
    total = F(0)
    while s:
        m = re.match(rf"({_N}) *([a-z-]+)\b", s)
        if not m:
            raise ValueError
        name, factor = _unit(m[2])
        if name != dim:
            raise ValueError
        total += F(m[1]) * factor
        s = s[m.end():].strip().removeprefix("and ")
    return total / scale


def _one(c, rule, trace, value, parse=_number, *, closest=False):
    errors = []
    for i, item in enumerate(c):
        try:
            parsed = parse(item)
            if closest:
                errors.append((abs(parsed - value), i))
            elif parsed == value:
                errors.append((0, i))
        except _BAD:
            if closest:
                return None
    if not errors:
        return None
    errors.sort()
    if len(errors) > 1 and errors[0][0] == errors[1][0]:
        return None
    return errors[0][1], "numeric_" + rule, trace, str(value)


def _measure(c, rule, trace, value, unit, *, closest=False):
    return _one(c, rule, trace + f" [{unit}]", value, lambda s: _quantity(s, unit), closest=closest)


def _round(value, place):
    step = F(_PLACES[place] if place in _PLACES else place)
    if step <= 0:
        raise ValueError
    return (1 if value >= 0 else -1) * math.floor(abs(value) / step + F(1, 2)) * step


def _places(q, c, v):
    """Distinguish rounding the total, rounding terms, and inverse rounding."""
    if m := re.fullmatch(rf"rounded to the nearest ({_PLACE}), [^?]+? (?:was|is) ({_N})\b.*?which number could be the actual [^?]+", q):
        return _one(c, "round_preimage", f"round candidate to {m[1]}", F(m[2]),
                    lambda s: _round(_number(s), m[1]))
    if m := re.search(rf"rounded .+ to the nearest ({_PLACE})\. the rounded .+ is ({_N})\. which number could be the actual .+", q):
        return _one(c, "round_preimage", f"round candidate to {m[1]}", F(m[2]),
                    lambda s: _round(_number(s), m[1]))
    if len(v) == 3 and (m := re.search(r"\b\d+ (\w+) .+?each day.+?rounded to the nearest (\d+) \1,.+?total number of \1 .+? in \d+ days", q)):
        return _measure(c, "rounded_rate", f"round {v[0]} to {m[2]}, multiply by {v[2]}",
                        _round(v[0], m[2]) * v[2], m[1])
    if m := re.search(rf"rounded to the nearest ({_PLACE})$", q):
        if len(set(v)) == 1 and re.search(r"what is|how many", q) and not re.search(r"[+*/÷×%]|\b(?:sum|product|difference|total|more|less|double|half)\b", q):
            x = v[0]
            return _one(c, "round", f"round {x} to {m[1]}", _round(x, m[1]))
    if m := re.fullmatch(rf"use rounding to estimate the (?:sum|difference) of ({_N} *[+-] *{_N}) to the nearest ({_PLACE})", q):
        return _one(c, "round", f"round {m[1]} to {m[2]}", _round(_number(m[1]), m[2]))
    if m := re.search(rf"(?:individual \w+ are rounded|by rounding) to the nearest ({_PLACE})\b", q):
        units = re.findall(rf"{_N} ([a-z]+)\b", q)
        if "total" in q and len(units) == len(v) and len({_unit(u) for u in units}) == 1:
            return _measure(c, "rounded_sum", f"sum after rounding {v} to {m[1]}",
                            sum(_round(x, m[1]) for x in v), units[0])
    if m := re.fullmatch(r"estimate (.+?)\. the (?:sum|difference|product|quotient) is between which numbers", q):
        x = _number(m[1])
        def between(s):
            a, b = map(_number, s.split(" and "))
            return a < x < b
        return _one(c, "bracket", f"{m[1]} = {x} lies in open interval", True, between)
    if m := re.fullmatch(r"(?:which of the following is the best estimate for|use compatible numbers to estimate the quotient) (.+)", q):
        return _one(c, "estimate", f"minimize absolute error from {m[1]}", _number(m[1]),
                    lambda s: _number(s.removeprefix("about ")), closest=True)
    if m := re.search(r"\b(\d+) written in expanded form$", q):
        terms = tuple(int(d) * 10**k for k, d in reversed(list(enumerate(m[1][::-1]))) if d != "0")
        return _one(c, "place_expansion", f"nonzero digit weights in {m[1]}", terms,
                    lambda s: tuple(map(int, s.split("+"))))
    if m := re.search(r"\b(\d+(?: *\+ *\d+)+) [a-z ]+\. what is .+ written in standard form$", q):
        return _one(c, "place_sum", m[1], _number(m[1]))
    if m := re.fullmatch(r"the value of the digit (\d) in (\d+) is how many times the value of the digit \1 in (\d+)", q):
        if m[2].count(m[1]) == m[3].count(m[1]) == 1 and m[1] != "0":
            a, b = (s[::-1].index(m[1]) for s in (m[2], m[3]))
            return _one(c, "place_ratio", f"10^{a}/10^{b}", F(10)**(a - b))
    if m := re.fullmatch(rf"solve ({_N}) ([a-z]+) over [a-z] ([a-z]+) *= *({_N}) \2 over ({_N}) \3\. round to the nearest ({_PLACE})(?: if necessary)?", q):
        return _one(c, "proportion", f"round {m[1]}*{m[5]}/{m[4]} to {m[6]}",
                    _round(F(m[1]) * F(m[5]) / F(m[4]), m[6]))


def _rates(q, c, v):
    """Use the matching quantity dimension to orient a proportion."""
    if m := re.fullmatch(rf"change ((?:{_N} [a-z]+ )+)to ([a-z]+)", q):
        return _measure(c, "convert", m[1], _quantity(m[1], m[2]), m[2])
    if m := re.fullmatch(rf"write the ratio of ({_N}) ([a-z]+) to ({_N}) ([a-z]+) as a fraction in simplest form", q):
        ratio = _quantity(m[1] + " " + m[2], m[4]) / F(m[3])
        def reduced(s):
            a, b = map(int, re.split(r" over |/", s))
            if b > 0 and math.gcd(a, b) == 1:
                return F(a, b)
        return _one(c, "ratio", f"{m[1]} {m[2]} / {m[3]} {m[4]}", ratio, reduced)
    if m := re.search(rf"in the ratio of ({_N}) to ({_N})\. which dimensions are in the correct ratio .+$", q):
        def aspect(s):
            a, b = s.replace("in.", "in").split(" by ")
            unit = b.split()[-1]
            return _quantity(a, unit) / _quantity(b, unit)
        return _one(c, "aspect", f"length ratio {m[1]}/{m[2]}", F(m[1]) / F(m[2]), aspect)
    if m := re.search(r"\b(\d+) (\w+) (?:and covers|covering) (\d+) (square \w+)\. what is the average number of \4 per (\w+)\? round .+?nearest whole number$", q):
        if m[2] == m[5] + "s" or m[2] == m[5].removesuffix("y") + "ies":
            u = " " + m[4] + " per " + m[5]
            return _one(c, "density", f"round {m[3]}/{m[1]}{u}", _round(F(m[3]) / F(m[1]), "integer"),
                        lambda s: _number(s.removesuffix(u)))
    if len(v) != 3 or min(v) <= 0 or "%" in q:
        return None
    a, b, d = v
    # Pair equal dimension mentions, e.g. A hours for B items and D hours.
    if re.search(r"at (?:this|that|the same) rate\b|\bfor every\b|\bcost \$|\bcalories in\b", q):
        labels = re.findall(rf"\$?{_N}(?:[ -][a-z-]+)?", q)
        labels = [item.split()[0] if item.startswith("$") else item for item in labels]
        if len(labels) != 3:
            return None
        names = ["$" if s.startswith("$") else re.sub(rf"^{_N}[ -]?", "", s) for s in labels]
        (x, sx), (y, sy), (z, sz) = map(_unit, names)
        if x == y or z not in (x, y) or not all(names):
            return None
        if z == x:
            unit, value = names[1], b * d * sz / (a * sx)
        else:
            unit, value = names[0], a * d * sz / (b * sy)
        ask = q.split("how ")[-1]
        if re.search(r"\b(?:more|fewer|extra|less|remaining|additional|left|twice|half|double)\b", ask):
            return None
        if ask == q or not (re.search(rf"\b{re.escape(unit)}\b", ask)
                or (unit == "$" and "cost" in ask)
                or (_unit(unit)[0] == "s" and "long" in ask)):
            return None
        return _measure(c, "rate", f"{labels[0]} per {labels[1]}, scale to {labels[2]}", value, unit)
    if (m := re.search(rf"\b{_N} ([a-z]+)\. each \w+ .+? ({_N} feet {_N} inches) long\. what is the total length", q)):
        return _measure(c, "combined_length", f"{a} * ({m[2]})", a * _quantity(m[2], "inch"), "inch")


def _equation(s):
    """Return the unique root of a candidate linear equation."""
    s = s.replace("÷", "/")
    if m := re.fullmatch(r"(\d+) */ *[a-z] *= *(\d+)", s):
        if F(m[1]) and F(m[2]):
            return F(m[1]) / F(m[2])
        raise ValueError
    left, right = s.split("=")
    poly = _op(_poly(left, times=True), "-", _poly(right, times=True))
    terms = [t for t in poly if t]
    if len(terms) != 1 or len(terms[0]) != 1:
        raise ValueError
    return -poly.get("", 0) / poly[terms[0]]


def _groups(q, c, v):
    """Apply a grouping law only after finding the relation and its operand count."""
    if len(v) < 2 or min(v) <= 0 or "%" in q:
        return None
    if m := re.search(rf"({_N}) (\w+) (?:each day )?for ({_N}) days", q):
        pairs = re.findall(rf"({_N}) (\w+) each day for ({_N}) days", q)
        if (len(pairs) * 2 == len(v) and "total number of" in q
                and all(item == m[2] for _, item, _ in pairs)):
            value = sum(F(x) * F(y) for x, _, y in pairs)
            return _one(c, "daily_total", f"sum of rate times duration for {pairs}", value)
    if len(v) == 4:
        a, b, d, e = v
        if (m := re.fullmatch(r"([a-z-]+) costs? \$[\d.]+ each and ([a-z-]+) costs? \$[\d.]+ each.*?\. what is the total cost of \d+ \1 and \d+ \2", q)):
            return _measure(c, "extended_cost", f"{a}*{d}+{b}*{e}", a * d + b * e, "$")
        if (len(re.findall(r"\d+ boxes .+?with \d+ [a-z ]+ in each box", q)) == 2
                and "closest to the total" in q):
            return _one(c, "estimate_groups", f"closest to {a}*{b}+{d}*{e}", a * b + d * e, closest=True)
        if q.count("each") == 1 and "total number of minutes" in q and q.count(" minutes") == 3:
            if re.search(r"each \d+ minutes long.+? \d+ .+? \d+ minutes long", q):
                return _measure(c, "duration_sum", f"{a}*{b}+{d}*{e}", a * b + d * e, "minutes")
    if len(v) == 3:
        a, b, d = v
        if re.search(r"\b(\d+) hours per week .+?\$[\d.]+ per hour\..+?weekly gross pay to \$[\d.]+\. what is the increase .+?weekly gross pay", q):
            return _measure(c, "weekly_change", f"{d}-{a}*{b}", d - a * b, "$")
        if m := re.search(r"\b(\d+) (\w+) .+?equal amounts of time .+? (\d+) over (\d+) (\w+) .+?how many (\w+)", q):
            if _unit(m[2]) == _unit(m[5]):
                return _measure(c, "equal_times", f"{a}/({b}/{d})", a * d / b, m[6])
        if (re.search(r"\b(?:sold|uses?) \d+ of (?:the|them)", q)
                and re.search(r"(?:rest|remaining).+?equally (?:among|into) \d+", q)):
            parser = _equation if "which equation" in q else _number
            if "each" in q and a >= b and (a - b) % d == 0:
                return _one(c, "split_remainder", f"({a}-{b})/{d}", (a - b) / d, parser)
        if m := re.search(rf"\b({_N}) (\w+)\b.*?each (\w+) (?:has|had|contains) {_N} (\w+)\b.+?{_N} more \4\b", q):
            if _unit(m[2]) == _unit(m[3]) and "total number of " + m[4] in q:
                return _measure(c, "groups_extra", f"{a}*{b}+{d}", a * b + d, m[4])
        if re.search(r"\b(\w+)s of (\w+)\..+? in each \1\. which expression shows the total number of \2", q):
            return _one(c, "group_subtotal", f"{a}*({b}+{d})", a * (b + d))
    if (m := re.search(r"equally among (\d+) (\w+), how many (\w+) will each", q)):
        items = re.findall(rf"({_N}) {m[3]}\b", q)
        if len(items) + 1 == len(v):
            return _measure(c, "equal_shares", f"sum({items})/{m[1]}", sum(map(F, items)) / F(m[1]), m[3])
    if len(v) != 2:
        return None
    a, b = v
    if m := re.search(r"\b(\d+) more (\w+) in the (\w+) than in the (\w+)\. .+?total of (\d+) \2, how many \2 .+? in the (\w+)$", q):
        if m[6] in (m[3], m[4]) and b >= a and (b - a) % 2 == 0:
            sign = 1 if m[6] == m[3] else -1
            return _measure(c, "sum_difference", f"({b}+{sign}*{a})/2", (b + sign * a) / 2, m[2])
    if total := re.search(r"\btotal of \d+ (\w+) (?:over|in) \d+ (\w+)\.", q):
        m = re.search(r"same number of (\w+) each (\w+)", q)
        if m and _unit(total[1]) == _unit(m[1]) and _unit(total[2]) == _unit(m[2]) and q.endswith("each " + m[2]):
            return _measure(c, "per_period", f"{a}/{b}", a / b, m[1])
    if m := re.search(r"\b(\d+) (\w+)\. each (\w+) (?:has|contains) \d+ (\w+)\. what is the total number of \4\b", q):
        if _unit(m[2]) == _unit(m[3]):
            return _measure(c, "group_total", f"{a}*{b}", a * b, m[4])
    if re.search(r"\btotal of \$[\d.]+ .+?each .+? (?:sold for|costs?) \$", q) and "total number of" in q:
        return _one(c, "sale_quantity", f"{a}/{b}", a / b)
    if re.search(r"\b\d+ (\w+) .+?each .+?worth \d+ \1\. how many", q):
        return _one(c, "score_count", f"{a}/{b}", a / b)
    if "at least how fast" in q and (m := re.search(r"\b\d+ (\w+) left .+?in \d+ (\w+)", q)):
        suffix = m[1] + " per " + m[2].removesuffix("s")
        return _one(c, "min_rate", f"{a}/{b} {suffix}", a / b, lambda s: _number(s.removesuffix(" " + suffix)))
    if re.search(r"\b\d+ (\w+) .+?each [a-z ]+holds \d+ \1\. how many [a-z ]+ needed for all", q):
        return _one(c, "capacity", f"ceil({a}/{b})", math.ceil(a / b))
    if re.search(r"\b\d+ (\w+) .+?least number of .+?all the \1 if each \w+ seats exactly \d+", q):
        return _one(c, "capacity", f"ceil({a}/{b})", math.ceil(a / b))
    if m := re.search(r"\b\d+ (\w+) .+?put \d+ \1 in each (\w+)\. how many (\w+) can .+? make$", q):
        if _unit(m[2]) == _unit(m[3]):
            return _measure(c, "complete_groups", f"floor({a}/{b})", math.floor(a / b), m[3])
    if m := re.search(r"\b(\d+) (\w+) of (\w+)\..+?\d+ (\w+) of \3 each (\w+)\. how many (\w+)", q):
        dim, sx = _unit(m[2])
        other, sy = _unit(m[4])
        if dim == other and _unit(m[5]) == _unit(m[6]) and "all" in q:
            return _measure(c, "duration", f"{a}*{sx}/({b}*{sy})", a * sx / (b * sy), m[6])
    if "each time" in q and re.search(r"\b\d+ (\w+)\..+? \d+ times\. what is the total number of \1s", q):
        return _one(c, "repetitions", f"{a}*{b}", a * b)
    if "times as many" in q and "which equation" in q:
        if re.search(r"\b\d+ (\w+) in .+?\d+ times as many \1 in the (.+?) as .+?number of \1, \w, in the \2$", q):
            return _one(c, "times_as_many", f"{a}*{b}", a * b, _equation)
    if m := re.search(r"\b(\d+) [a-z ]+ that each have (\d+) (\w+) .+?what is the total number of \3 .+?all", q):
        return _measure(c, "group_total", f"{a}*{b}", a * b, m[3])
    if "number sentence" in q:
        if re.search(r"\b\d+ (\w+) in each [a-z ]+\. which .+?with \d+ \1$", q):
            return _one(c, "group_equation", f"{b}/{a}", b / a, _equation)
        if re.search(r"\b\d+ (\w+)\. each \w+ has [a-z] [a-z ]+\. there are a total of \d+ ([a-z ]+) in the \1\. which.+?number of \2 in each", q):
            return _one(c, "group_equation", f"{b}/{a}", b / a, _equation)
    if re.search(r"of these, \d+ .+?the remaining .+?which equation", q):
        return _one(c, "remainder_equation", f"{a}-{b}", a - b, _equation)
    if m := re.search(r"\b\d+ (\w+) .+?\d+ \1 .+?each \w+\. which expression.+?total number of", q):
        # A coincidental value of a different operation is not a rate model.
        return _one(c, "count_expression", f"{a}/{b}", a / b,
                    lambda s: _number(s) if re.fullmatch(r"\d+ *[/÷] *\d+", s) else None)


def _percent(q, c, v):
    if len(v) == 2:
        a, b = v
        if re.search(r"\b\d+ [a-z ]+, which (?:was|is) (?:only )?\d+% of .+?\. what (?:was|is) the total number of", q) and 0 < b <= 100:
            return _one(c, "percent_whole", f"100*{a}/{b}", 100 * a / b)
        if m := re.search(r"\b\d+% (increase|decrease) in the number of (\w+) .+?currently there are \d+ \2 .+?with the proposed \1", q):
            factor = (100 + a if m[1] == "increase" else 100 - a) / 100
            return _measure(c, "percent_change", f"{b}*({factor})", b * factor, m[2])
    if m := re.fullmatch(r"there are (\d+) (\w+) .+?, and (\d+) over (\d+) (.+?)\. how many \2 \5", q):
        return _one(c, "part", f"{m[1]}*{m[3]}/{m[4]}", F(m[1]) * F(m[3]) / F(m[4]))
    if len(v) == 2 and (m := re.search(r"\b\d+-(\w+) .+?nearest whole \1\) if .+? (increases|decreases) by \d+%", q)):
        a, b = v
        factor = (100 + b if m[2] == "increases" else 100 - b) / 100
        return _measure(c, "rounded_change", f"round {a}*{factor}", _round(a * factor, "integer"), m[1])
    if m := re.fullmatch(r"what is (\w+) (\w+)s? of (\d+)", q):
        nums = "zero one two three four five six seven eight nine ten".split()
        dens = "zero whole half third fourth fifth sixth seventh eighth ninth tenth".split()
        frac = F(nums.index(m[1]), dens.index(m[2].removesuffix("s")))
        return _one(c, "fraction", f"{frac}*{m[3]}", frac * F(m[3]))


def _arithmetic(q, c, v):
    if m := re.fullmatch(r"(?:what is|find the product of) (.+?)(?: mentally using the distributive property)?", q):
        # Plain operator expressions already have a canonical proof in
        # mmlu_pro_proof. Only extend "what is" for implicit multiplication.
        implicit = re.search(r"[\d)] *\(", m[1])
        if ((implicit or q.startswith("find the product of "))
                and re.fullmatch(r"[\d.() ÷×]+", m[1]) and re.search("[÷×(]", m[1])):
            return _one(c, "product", m[1], _number(m[1]))
    if m := re.fullmatch(r"which number (?:is a multiple of|has an absolute value (?:greater|less) than) (\d+)", q):
        n = F(m[1])
        def valid(s):
            x = _number(s)
            if "multiple" in q:
                return x % n == 0
            return abs(x) > n if "greater" in q else abs(x) < n
        return _one(c, "predicate", f"multiple of {n}" if "multiple" in q else f"abs(x) {'>' if 'greater' in q else '<'} {n}", True, valid)
    if m := re.search(r"\bnumber is a factor of (\d+)\. which number could be .+? number$", q):
        n = F(m[1])
        def divisor(s):
            x = _number(s)
            return x.denominator == 1 and x > 0 and n % x == 0
        return _one(c, "divisor", f"positive integer divisor of {n}", True, divisor)
    if m := re.fullmatch(r"for \((\d+), *(\d+)\), use the euclidean algorithm to find their gcd", q):
        return _one(c, "gcd", f"gcd({m[1]}, {m[2]})", math.gcd(int(m[1]), int(m[2])))
    if m := re.fullmatch(r"what is the (\d+)(?:st|nd|rd|th) term in a (?:sequence|series) in which the first term is (-?\d+) and each subsequent term is (-?\d+) multiplied by the preceding term", q):
        n, a, r = map(int, m.groups())
        if 1 <= n <= 128 and abs(r) < 100000:
            return _one(c, "geometric", f"{a}*({r})^({n}-1)", a * r**(n - 1))
    if m := re.fullmatch(r"the first term of a .+?sequence is (\d+), and each successive term is the sum of all the previous terms of the sequence\. what is the value of the first term which exceeds (\d+)", q):
        a, n = map(int, m.groups())
        if a > 0:
            x = a
            while x <= n:
                x *= 2
            return _one(c, "partial_sum", f"initial {a}, running sum doubles until >{n}", x)
    if "number pattern" in q and len(v) >= 3:
        step = v[1] - v[0]
        if any(b - a != step for a, b in zip(v, v[1:])):
            return None
        if "next two terms" in q:
            return _one(c, "progression", f"continue {v[-1]} by {step}", (v[-1] + step, v[-1] + 2 * step),
                        lambda s: tuple(map(F, s.split(","))))
        if "adding the same amount each time" in q and (m := re.search(r"what will be the (\w+) number in the pattern$", q)):
            i = "first second third fourth fifth sixth seventh eighth ninth tenth".split().index(m[1])
            return _one(c, "progression", f"{v[0]}+{i}*{step}", v[0] + i * step)
        if "skip-counting" in q and "same rule" in q:
            def differences(s):
                a = tuple(map(F, s.rstrip(".").split(",")))
                return {y - x for x, y in zip(a, a[1:])}
            return _one(c, "common_difference", f"common difference {step}", {step}, differences)


def _explicit(q, c, v):
    # A formula explicitly supplied for the requested quantity takes precedence
    # over extracting individual operands from the accompanying story.
    if "number sentence" in q:
        if m := re.search(r"(\d+ *÷ *[a-z] *= *\d+|\d+ *× *\d+ *= *[a-z]) (which number sentence shows another way|how many ([a-z]+))", q):
            x = _equation(m[1])
            if m[3]:
                return _measure(c, "given_equation", m[1], x, m[3])
            return _one(c, "equivalent_equation", m[1], x, _equation)
    if "expression" in q or "multiplying" in q:
        if m := re.search(r"(?:expression |multiplying |\. )([()\d ]{1,40}×[()\d ×]{1,40})\.? (?:to find .+?\. )?which expression (?:is equal|shows another way|can also be used)", q):
            return _one(c, "given_product", m[1], _number(m[1]))
        if m := re.search(r"expression below .+?\. (\d+ *× *\d+) (?:what is the total number of|how many) ([a-z-]+)", q):
            return _measure(c, "given_product", m[1], _number(m[1]), m[2])
    if m := re.search(r"the total ([a-z]+) of ([a-z ]+) is ([\d +()×]+) ([a-z]+)\. what is the total \1 of \2$", q):
        return _measure(c, "given_sum", m[3], _number(m[3]), m[4])
    if m := re.fullmatch(r"which expression represents the phrase(?: below)?\? (\d+) (fewer|less|more) than a number, ([a-z])", q):
        term = m[3] + ("+" if m[2] == "more" else "-") + m[1]
        return _one(c, "phrase", term, _poly(term), _poly)
    if m := re.fullmatch(r"which equation represents (\d+) (less|more) than a number, ([a-z]), is equal to (\d+)", q):
        equation = m[3] + ("-" if m[2] == "less" else "+") + m[1] + "=" + m[4]
        return _one(c, "phrase_equation", equation, _equation(equation), _equation)
    if len(v) == 3 and "which expression is the closest estimate" in q:
        units = re.findall(rf"{_N} (\w+)", q)
        if len(units) == 3 and len(set(units)) == 1 and "how many " + units[0] in q:
            return _one(c, "estimate_sum", f"closest to sum of {v}", sum(v), closest=True)


def _geometry(q, c, v):
    if m := re.search(rf"(?:a )?length of ({_N}) (\w+),? (?:a )?width of ({_N}) \2,? and (?:a )?height of ({_N}) \2", q):
        a, b, d = map(F, (m[1], m[3], m[4]))
        if "surface area" in q and "rectangular prism" in q and "square " + m[2] in q:
            return _one(c, "box_area", f"2*({a}*{b}+{b}*{d}+{d}*{a})", 2 * (a * b + b * d + d * a))
        if "volume" in q and ("rectangular" in q or "case" in q or "box" in q) and "cubic " + m[2] in q:
            return _one(c, "box_volume", f"{a}*{b}*{d}", a * b * d)
    if len(v) == 2 and "rectangular" in q and ("perimeter" in q or "fencing around" in q):
        if m := re.search(rf"width [a-z ]*({_N}) (\w+) and [a-z ]*length [a-z ]*({_N}) \2", q):
            if "three sides" not in q and ("how many " + m[2] in q or "perimeter" in q):
                a, b = v
                return _measure(c, "perimeter", f"2*({a}+{b})", 2 * (a + b), m[2])
    if len(v) == 1 and (m := re.search(rf"(radius|diameter) of (?:about )?({_N}) (\w+)\.", q)):
        d = v[0] * (2 if m[1] == "radius" else 1)
        if "closest to the circumference" in q:
            return _measure(c, "circumference", f"{d}*pi", math.pi * d, m[3], closest=True)
        if "which equation" in q and "distance in " + m[3] + " around" in q:
            def multiplier(s):
                if term := re.fullmatch(r"c *= *([\d.]+) *π", s):
                    return _number(term[1])
            return _one(c, "pi_coefficient", f"circumference = {d}*pi", d, multiplier)
    if m := re.fullmatch(r"what is the slope of the line that passes through the points \((-?\d+), *(-?\d+)\) and \((-?\d+), *(-?\d+)\)", q):
        a, b, x, y = map(F, m.groups())
        return _one(c, "slope", f"({y}-{b})/({x}-{a})", (y - b) / (x - a))


def _comparison(q, c, v):
    if len(v) == 2:
        a, b = v
        if m := re.search(r"\b\d+ ([a-z ]+)\. [^\d]+\d+ \1\. (?:which .+?best estimate of )?how many more \1 ", q):
            return _measure(c, "compare", f"absolute difference {a} and {b}", abs(a - b), m[1], closest="estimate" in q)
        if m := re.search(r"elevation -?\d+ (\w+)\).+?elevation -?\d+ \1\)\. what is the difference in elevation", q):
            return _measure(c, "displacement", f"absolute difference {a} and {b}", abs(a - b), m[1])
        if m := re.search(r"\d+ (\w+) below sea level.+?\d+ \1 above sea level.+?best estimate of the distance", q):
            return _measure(c, "displacement", f"{a}+{b}", a + b, m[1], closest=True)
    if m := re.search(r"\b(\d+ over \d+) (\w+) in the (\w+) and (\d+ over \d+) \2 in the (\w+)\. how much farther .+? in the \3 than in the \5$", q):
        return _measure(c, "difference", f"{m[1]} minus {m[4]}", _number(m[1]) - _number(m[4]), m[2])
    if len(v) == 5 and "at the same rate" in q and "how many more" in q:
        matches = re.findall(r"(\d+) (\w+) in (\d+) (\w+)", q)
        if len(matches) == 2 and matches[0][1::2] == matches[1][1::2]:
            a, b, d, e, t = v
            unit, period = matches[0][1::2]
            if e == t and "how many more " + unit in q and f"same rate for {t} {period}" in q and a * t / b >= d:
                return _measure(c, "rate_difference", f"{a}*{t}/{b}-{d}", a * t / b - d, unit)


_CLOCK = r"(?:1[0-2]|[1-9]):[0-5]\d [ap]\.m\.?"


def _clock(s):
    if not re.fullmatch(_CLOCK, s):
        raise ValueError
    time, ampm = s.split()
    h, m = map(int, time.split(":"))
    return 60 * (h % 12) + (720 if ampm.startswith("p") else 0) + m


def _time(q, c, v):
    if m := re.search(rf"(\w+) finished .+? (\d+) minutes (before|after) (\w+)\. if \4 finished .+? at ({_CLOCK}), what time did \1 finish", q):
        delta = int(m[2]) * (-1 if m[3] == "before" else 1)
        return _one(c, "elapsed", f"{m[5]} plus {delta} minutes", (_clock(m[5]) + delta) % 1440, _clock)
    if "at the same time" in q and "next time" in q:
        start = re.findall(_CLOCK, q)
        intervals = list(map(int, re.findall(r"every (\d+) minutes", q)))
        if len(start) == 1 and len(intervals) >= 2 and min(intervals) > 0 and "begin" in q:
            return _one(c, "periods", f"{start[0]} plus lcm{intervals} minutes",
                        (_clock(start[0]) + math.lcm(*intervals)) % 1440, _clock)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if (not isinstance(question, str) or not isinstance(choices, (tuple, list))
            or not 2 <= len(choices) <= 26 or not all(isinstance(x, str) and x.strip() for x in choices)):
        return None
    if (len(question) > 480 or not re.search(r"\d", question) or any(len(x) > 170 for x in choices)
            or re.search(r"[\\{}<>]|\b(?:not|except|without|probability|interest|tax|discount|fee)\b", question, re.I)):
        return None
    q = _clean(question)
    if re.search(r"\d{15}|\d+\.\d{13}|\d,\d", q):
        return None
    c = tuple(map(_clean, choices))
    v = tuple(map(F, re.findall(rf"-?{_N}", q)))
    for solver in (_explicit, _places, _rates, _percent, _groups, _comparison, _geometry, _time, _arithmetic):
        try:
            if hit := solver(q, c, v):
                return hit
        except _BAD:
            continue
    return None
