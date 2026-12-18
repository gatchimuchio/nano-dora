"""Exact, bounded time-value calculations for unambiguous textbook questions.

A whole-question grammar assigns each cash flow its sign, date and recurrence.
Unspecified day counts, fees, irregular deposits and unsupported timing abstain.
The terminal decimal precision comes from the choice set, never from distance
to the closest offered answer. No market data or personal advice is involved.
"""

from __future__ import annotations

import re
from fractions import Fraction

Result = tuple[int, str, str, str]
_FREQ = {"annually": 1, "yearly": 1, "semiannually": 2, "semi-annually": 2,
         "quarterly": 4, "monthly": 12}
_WORDS = "one two three four five six seven eight nine ten eleven twelve".split()
_ORD = "first second third fourth fifth sixth seventh eighth ninth tenth".split()
_NUM = r"(?:[0-9]{1,12}|[0-9]{1,3}(?:,[0-9]{3}){1,3})(?:\.[0-9]{1,8})?"
_P = rf"\$ *(?P<p>{_NUM})"
_R = r"(?P<r>[0-9]{1,3}(?:\.[0-9]{1,6})?) *(?:%|percent)"
_N = r"(?P<n>[1-9][0-9]?|" + "|".join(_WORDS) + ")"
_Y = _N + r" *years?"
_F = r"compounded (?P<f>" + "|".join(_FREQ) + ")"
_NAME = (r"(?:(?:mr|mrs|ms)\. )?(?!(?:not|no|nobody|never|neither|if|unless)\b)"
         r"[a-z]{1,24}(?: (?!not\b|never\b)[a-z]{1,24})?")
_ASK = r"(?:what (?:is|will be)|calculate|find|determine)"
_DEPOSIT = rf"{_NAME} (?:invests?|deposits?|deposited|put|placed) {_P}"
_OPTION = re.compile(rf"(?P<sign>-?) *(?P<currency>\$?) *(?P<num>{_NUM}) *(?P<percent>%?)")


def _years(raw: str) -> int:
    return int(raw) if raw.isdigit() else _WORDS.index(raw) + 1


def _num(raw: str) -> Fraction:
    return Fraction(raw.replace(",", ""))


def _pick(choices: tuple[str, ...], rule: str, expression: str, value: Fraction,
          rate: bool = False, decimal_only: bool = False) -> Result | None:
    parsed = []
    units = set()
    places = 0
    for c in choices:
        m = _OPTION.fullmatch(c.strip())
        if not m or (rate and m["currency"]) or (m["percent"] and (not rate or decimal_only)):
            return None
        units.add((m["currency"], m["percent"]))
        places = max(places, len(m["num"].partition(".")[2]))
        parsed.append((-1 if m["sign"] else 1) * _num(m["num"]))
    if len(units) != 1 or (rate and units == {("", "")} and places == 0):
        return None
    percent = units == {("", "%")}
    displayed = value * (100 if percent else 1)
    scale = 10 ** places
    # Round once, to the finest precision represented across all choices.
    ticks = int(abs(displayed) * scale + Fraction(1, 2))
    result = Fraction(-ticks if displayed < 0 else ticks, scale)
    if parsed.count(result) != 1:
        return None
    suffix = "%" if percent else ""
    return (parsed.index(result), "interest_" + rule,
            f"{expression}, half-up({places}){suffix}", str(result) + suffix)


# A single deposit with explicit compounding. Resolve the quantity requested
# separately from the compounding frequency and the principal.
_SINGLE = (
    ("balance", rf"{_DEPOSIT} for {_Y} at {_R}(?: interest)?,? {_F}\. "
                rf"{_ASK} (?:its|the) (?:accumulated value|balance|future value)"),
    ("balance", rf"for a {_P} investment, {_ASK} the future value (?:of the investment )?"
                rf"if the interest rate is {_R} {_F} for {_Y}"),
    ("balance", rf"{_DEPOSIT} (?:in|into) an account that (?:bears interest at the rate *of|pays) "
                rf"{_R},? {_F}\. if (?:he|she) leaves (?:the )?\$ *(?P<same>{_NUM}) for {_Y}, "
                r"how much will (?:he|she) have"),
    ("earned", rf"{_DEPOSIT} in a (?:bank|savings account) (?:which|that) pays {_R} interest,? {_F}\. "
               rf"how much interest did (?:he|she) (?:get|earn) after {_Y}"),
    ("earned", rf"(?:{_NAME} wishes to find out )?how much interest "
               rf"(?:(?:he|she) will receive|will (?:he|she|i) (?:earn|receive)) on {_P} "
               rf"if the rate is {_R} {_F} for {_Y}"),
    ("earned", rf"{_NAME}'s {_P} earns interest at (?:the rate of )?{_R} for {_Y},? {_F}\. "
               r"(?:calculate the interest|show how (?:he|she) would calculate the interest "
               r"without the aid of a formula or a table)"),
    ("present", rf"{_ASK} the present value of {_P} (?:received|due|payable) in {_Y}(?:' time)? "
                rf"if the discount rate is {_R}"),
    ("present", rf"if a cash flow of {_P} has a discount rate of {_R} and (?:is )?to be received "
                rf"in {_Y}, {_ASK} the present value of the cash flow"),
    ("present", rf"{_ASK} the present value of {_P} (?:in|due in) {_Y} at {_R},? {_F}"),
    ("balance", rf"{_ASK} the (?:future value|balance) of {_P} (?:invested )?at {_R},? {_F} for {_Y}"),
    ("earned", rf"{_ASK} the compound interest on {_P} at {_R},? {_F} for {_Y}"),
)


def _single(q: str, choices: tuple[str, ...]) -> Result | None:
    for rule, pattern in _SINGLE:
        if not (m := re.fullmatch(pattern, q)):
            continue
        p, r, n = _num(m["p"]), _num(m["r"]) / 100, _years(m["n"])
        if m.groupdict().get("same") and _num(m["same"]) != p:
            return None
        f = _FREQ.get(m.groupdict().get("f"), 1)
        power = -n * f if rule == "present" else n * f
        value = p * (1 + r / f) ** power
        expr = f"{p}*(1+({r})/{f})^({power})"
        if rule == "earned":
            value -= p
            expr += f"-{p}"
        return _pick(choices, rule, expr, value)
    return None


def _stream(q: str, choices: tuple[str, ...]) -> Result | None:
    # Cash flows occur at periods start ... start+n-1 and are valued at t.
    cost = Fraction(0)
    if m := re.fullmatch(rf"{_ASK} the (?P<when>future|present) value of an? "
                         rf"(?P<type>ordinary annuity|annuity due) of {_P} per year for {_Y} at {_R}"
                         r"(?: rate of return)?", q):
        f = 1
        n = _years(m["n"])
        start = int(m["type"] == "ordinary annuity")
        t = n if m["when"] == "future" else 0
    elif m := re.fullmatch(rf"if at the (?P<timing>beginning|end) of each month a deposit of {_P} "
                           rf"is made in an account that pays {_R} compounded monthly, "
                           rf"what will the final amount be after {_Y}", q):
        f = 12
        t = n = f * _years(m["n"])
        start = int(m["timing"] == "end")
    elif m := re.fullmatch(rf"for (?:the )?{_N} payments of {_P} each end-of-year, with {_R} rate of return, "
                           rf"{_ASK} the present value if the first payment is made at the end of "
                           r"(?:the )?(?P<first>" + "|".join(_ORD) + ") year", q):
        f, t, n = 1, 0, _years(m["n"])
        start = _ORD.index(m["first"]) + 1
    elif m := re.fullmatch(rf"given a {_R} discount rate with cash inflows of {_P} at the end of each year "
                           rf"for {_Y} and an initial investment of \$ *(?P<cost>{_NUM}), "
                           rf"{_ASK} the net present value", q):
        f, t, n, start = 1, 0, _years(m["n"]), 1
        cost = _num(m["cost"])
    else:
        return None
    p, r = _num(m["p"]), _num(m["r"]) / (100 * f)
    # Geometric sum works for deferred and advance payments alike.
    factor = ((1 + r) ** n - 1) / r if r else n
    value = p * factor * (1 + r) ** (t - start - n + 1) - cost
    expr = f"sum({p}*(1+{r})^({t}-i), i={start}..{start+n-1})-{cost}"
    return _pick(choices, "cash_flows", expr, value)


def infer(question: str, choices: tuple[str, ...]) -> Result | None:
    if not isinstance(question, str) or len(question) > 768 or not isinstance(choices, tuple):
        return None
    if not 2 <= len(choices) <= 26 or any(not isinstance(c, str) or len(c) > 48 for c in choices):
        return None
    q = " ".join(question.lower().replace("’", "'").split())
    if ("%" not in q and "percent" not in q) or re.search(r"\b(?:not|except|unless|never)\b", q):
        return None
    q = q.removesuffix("?").removesuffix(".")
    if m := re.fullmatch(rf"{_ASK} the effective (?:annual )?(?:rates?|yield)"
                         rf"(?P<decimal> \(between 0 and 1\))? (?:for|of) {_R},? {_F}"
                         r"(?P<numeric>\? return the numeric value)?", q):
        r, f = _num(m["r"]) / 100, _FREQ[m["f"]]
        return _pick(choices, "effective", f"(1+({r})/{f})^{f}-1", (1 + r / f) ** f - 1,
                     rate=True, decimal_only=bool(m["decimal"]))
    # Never infer simple interest solely from the term of a loan.
    if m := re.fullmatch(rf"{_ASK} the simple interest on {_P} at {_R}(?: per year)? "
                         rf"for {_N} (?P<unit>years?|months?)", q):
        p, r = _num(m["p"]), _num(m["r"]) / 100
        t = Fraction(_years(m["n"]), 12 if m["unit"].startswith("month") else 1)
        return _pick(choices, "simple", f"{p}*{r}*{t}", p * r * t)
    return _single(q, choices) or _stream(q, choices)
