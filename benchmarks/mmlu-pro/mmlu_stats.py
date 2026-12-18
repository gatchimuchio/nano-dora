"""MMLU-Pro descriptive and distributional calculations from stated premises.

Only a complete recognized task licenses a calculation. In particular, an
observed standard deviation does not imply normality. All arithmetic except
square roots and distribution functions uses fractions. No labels or external
data are consulted. HDS owns admission and fallback.
"""
from collections import Counter
from fractions import Fraction
from math import isfinite, sqrt, ulp
import re
from statistics import NormalDist


_NUM = r"[+-]?(?:[0-9]{1,10}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})"
_SERIES = rf"{_NUM}(?:(?:, (?:and )?| and ){_NUM}){{0,127}}"
_ASK = r"(?:calculate|determine|find|what is|compute) (?:the )?"
_MEASURES = re.compile(
    _ASK + r"(?:(?P<den>sample|population) )?(?P<stat>variance|standard deviation|mode|range) "
    r"of (?:the )?(?:(?P<group>sample|population)(?: of)? )?"
    r"(?:(?:measurements|observations|data|values|numbers)[:]? )?"
    rf"(?P<series>{_SERIES})"
)
_PMF = re.compile(
    _ASK + r"(?:theoretical )?variance of (?:a|the) random variable(?: x)? "
    r"with (?:the following )?probability distribution[.:] x pr\(x ?= ?x\)"
    rf"((?: {_NUM} \([0-9]{{1,8}}/[1-9][0-9]{{0,7}}\)){{2,100}})"
)
_UNIFORM = re.compile(
    _ASK + r"variance of (?:a|the) random variable x (?:that is |which is )?"
    rf"uniformly distributed (?:over|on) (?:the interval )?\[({_NUM}), ?({_NUM})\]"
)
_PARAM = rf"(?:a )?mean (?:of )?(?P<mu>{_NUM}) and (?:a )?standard deviation (?:of )?(?P<sd>{_NUM})"
_NORMAL = re.compile(
    r"(?:(?:if |suppose |suppose that )?(?:(?:a |the )?random variable )?x "
    r"(?:is normally distributed|has a normal distribution),? with " + _PARAM +
    r"|given (?P<params>.+?) for (?:a set of )?(?:measurements|values|observations) "
    r"that (?:is|are) normally distributed)[.,] (?P<task>.+)"
)
_Z = re.compile(
    r"(?:what z[- ]scores? corresponds? to|(?:find|compute|calculate) (?:the )?z[- ]scores? for) "
    rf"(?:a )?(?:raw )?scores? (?:of )?({_SERIES})"
)
_BETWEEN = re.compile(
    _ASK + r"probability that (?:x|a randomly selected observation) is "
    rf"between ({_NUM}) and ({_NUM})"
)
_EVENT = re.compile(_ASK + rf"p\( ?({_NUM}) ?(?:<|<=|≤) ?x ?(?:<|<=|≤) ?({_NUM}) ?\)")
_TAIL = re.compile(_ASK + rf"probability that x is (greater than|less than|above|below) ({_NUM})")
_SYMBOLIC_TAIL = re.compile(_ASK + rf"p\( ?x ?(<=?|>=?|[≤≥]) ?({_NUM}) ?\)")
_CUTOFF = re.compile(
    rf"the probability is (?P<p>{_NUM}) that (?:a value|an observation) (?:selected at random|drawn) "
    r"from a normal distribution with " + _PARAM + r" will be (?P<side>above|below) what (?:number|value)"
)
# Require a repeated physical quantity and matching units. A measured mean
# and variance of an unrelated population do not determine this percentile.
_PERCENTILE = re.compile(
    r"(?:assume that |suppose that )?(?:the )?(?P<measure>mass|height|length|weight)"
    r"(?:es|s) of (?P<group>[a-z -]{1,60})s are normally distributed with "
    rf"(?:a )?mean of (?P<mu>{_NUM}) (?P<unit>g|kg|cm|mm|m|lb) and "
    rf"(?:a )?standard deviation of (?P<sd>{_NUM}) (?P=unit)[.,] "
    r"what (?P=measure) of (?P<object>[a-z-]+) (?:would be|is) the (?P<p>[0-9]{1,2})"
    r"(?:st|nd|rd|th) percentile of the (?P=measure)(?:es|s) of all the (?P=object)s"
)
_PROPORTION = re.compile(
    r"the (?:average|mean) number of (?P<measure>[a-z]+) (?:in|per) (?P<group>[a-z -]{1,64})s "
    rf"is (?P<mu>{_NUM}),? with (?:a )?standard deviation of (?P<sd>{_NUM})\. "
    r"if the number of (?P=measure) per (?P<item>[a-z -]{1,48}) is normally distributed, "
    r"what percent(?:age)? of (?P=item)s (?:contain|have) (?P<side>more|less) than "
    rf"(?P<x>{_NUM}) (?P=measure)"
)


def _observations(text):
    # A comma without a following space could be a thousands separator.
    return tuple(map(Fraction, re.findall(_NUM, text)))


def _descriptive(q):
    if m := _MEASURES.fullmatch(q):
        xs = _observations(m["series"])
        if len(xs) < 2 or (m["den"] and m["group"] and m["den"] != m["group"]):
            return None
        stat = m["stat"]
        if stat == "mode":
            counts = Counter(xs)
            frequency = max(counts.values())
            if frequency == 1:
                return "mode", "all frequencies = 1", ("no mode",), ""
            modes = [x for x in counts if counts[x] == frequency]
            if len(modes) == 1:
                return "mode", f"unique maximum frequency = {frequency}", tuple(modes), ""
            return None
        if stat == "range":
            return "range", f"{max(xs)} - {min(xs)}", (max(xs) - min(xs),), ""
        denominator = m["den"] or m["group"]
        if denominator is None:
            return None
        n = len(xs)
        center = sum(xs) / n
        ss = sum((x - center) ** 2 for x in xs)
        divisor = n - int(denominator == "sample")
        variance = ss / divisor
        formula = f"{ss}/{divisor} (mean={center})"
        if stat == "variance":
            return denominator + "_variance", formula, (variance,), ""
        return denominator + "_sd", f"sqrt({ss}/{divisor}) (mean={center})", (sqrt(variance),), ""
    if m := _UNIFORM.fullmatch(q):
        lo, hi = map(Fraction, m.groups())
        if hi > lo:
            return "uniform_variance", f"({hi} - {lo})^2/12", ((hi - lo)**2 / 12,), ""
    if m := _PMF.fullmatch(q):
        pairs = [(Fraction(x), Fraction(p)) for x, p in re.findall(rf"({_NUM}) \(([0-9]+/[0-9]+)\)", m[1])]
        if len({x for x, p in pairs}) != len(pairs) or sum(p for x, p in pairs) != 1:
            return None
        first = sum(x * p for x, p in pairs)
        second = sum(x**2 * p for x, p in pairs)
        return "pmf_variance", f"E[X^2]-E[X]^2={second}-({first})^2", (second - first**2,), ""


def _normal(q):
    if m := _NORMAL.fullmatch(q):
        params = re.fullmatch(_PARAM, m["params"]) if m["params"] else m
        if not params or Fraction(params["sd"]) <= 0:
            return None
        mu, sd = Fraction(params["mu"]), Fraction(params["sd"])
        task = m["task"]
        if raw := _Z.fullmatch(task):
            xs = _observations(raw[1])
            return "z_scores", f"(x-({mu}))/{sd}, x={raw[1]}", tuple((x - mu) / sd for x in xs), ""
        dist = NormalDist(float(mu), float(sd))
        if interval := _BETWEEN.fullmatch(task) or _EVENT.fullmatch(task):
            lo, hi = map(float, interval.groups())
            if lo < hi:
                return "normal_interval", f"N({mu},sd={sd}) CDF({hi})-CDF({lo})", (dist.cdf(hi) - dist.cdf(lo),), ""
        if tail := _TAIL.fullmatch(task) or _SYMBOLIC_TAIL.fullmatch(task):
            upper = tail[1] in {"above", "greater than", ">", ">=", "≥"}
            x = float(tail[2])
            p = dist.cdf(x)
            return "normal_tail", f"N({mu},sd={sd}) P(X{'>' if upper else '<'}{x})", (1 - p if upper else p,), ""
    elif m := _CUTOFF.fullmatch(q) or _PERCENTILE.fullmatch(q):
        mu, sd, p = map(float, m.group("mu", "sd", "p"))
        unit = ""
        if m.re is _PERCENTILE:
            if m["group"].split()[-1] != m["object"]:
                return None
            p, unit = p / 100, m["unit"]
        elif m["side"] == "above":
            p = 1 - p
        if sd > 0 and 0 < p < 1:
            return "normal_quantile", f"N({mu},sd={sd}) invCDF({p})", (NormalDist(mu, sd).inv_cdf(p),), unit
    elif m := _PROPORTION.fullmatch(q):
        mu, sd, x = map(float, m.group("mu", "sd", "x"))
        if sd > 0 and (" " + m["group"]).endswith(" " + m["item"]):
            p = NormalDist(mu, sd).cdf(x)
            upper = m["side"] == "more"
            return "normal_percent", f"100*N({mu},sd={sd}) P(X{'>' if upper else '<'}{x})", (100 * (1 - p if upper else p),), "%"


def _matches(value, token, rule):
    if isinstance(value, str):
        return token == value
    if token.startswith("(") and token.endswith(")"):
        token = token[1:-1]
    if re.fullmatch(r"[+-]?[0-9]{1,10}/[1-9][0-9]{0,9}", token):
        return value == Fraction(token)
    if not re.fullmatch(_NUM, token):
        return False
    number = Fraction(token)
    if value == number:
        return True
    places = len(token.partition(".")[2])
    if places < (2 if rule in {"normal_interval", "normal_tail"} else 1):
        return False
    # Never choose a nearest distractor or resolve an exact half-unit tie.
    delta = abs(value - number) * 10**places
    if isinstance(delta, Fraction):
        return delta < Fraction(1, 2)
    return delta < 0.5 - max(1e-6, 8 * ulp(value) * 10**places)


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if len(question) > 2000 or not 2 <= len(choices) <= 26:
        return None
    q = " ".join(question.lower().replace("−", "-").split()).rstrip("?.")
    if not re.search(r"\b(?:mode|variance|standard deviation|range)\b", q):
        return None
    result = _descriptive(q) or _normal(q)
    if not result:
        return None
    rule, expression, values, unit = result
    if any(isinstance(x, float) and not isfinite(x) for x in values):
        return None
    if rule in {"normal_tail", "normal_interval", "normal_percent"} and not 0 < values[0] < (100 if unit else 1):
        return None
    matches = []
    for i, choice in enumerate(choices):
        text = choice.strip().lower().replace("−", "-")
        if len(text) > 512 or (unit and not text.endswith(unit)):
            return None
        tokens = tuple(t.strip() for t in text.removesuffix(unit).split(","))
        if len(tokens) != len(values):
            return None
        for token in tokens:
            if rule == "mode" and token == "no mode":
                continue
            raw = token[1:-1] if token.startswith("(") and token.endswith(")") else token
            if not re.fullmatch(_NUM, raw) and not re.fullmatch(r"[+-]?[0-9]{1,10}/[1-9][0-9]{0,9}", raw):
                return None
        if all(_matches(x, t, rule) for x, t in zip(values, tokens)):
            matches.append(i)
    if len(matches) == 1:
        return matches[0], "stats_" + rule, expression, ", ".join(map(str, values)) + unit
    return None
