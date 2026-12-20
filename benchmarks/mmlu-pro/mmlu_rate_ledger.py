# SPDX-License-Identifier: Apache-2.0
"""Exact rate/quantity and price-relation ledgers.

Extract roles from input text before examining candidates. Ambiguous rate,
quantity, event, monetary base or extra adjustment is not a proof.
All values are exact rational numbers until the requested display rounding.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from mmlu_commerce import _num, _N, _MIX

_M = rf"\$\s*({_N})(?![\d]|[.,]\d)"
_R = rf"({_MIX}|{_N})\s*(?:%|percent)"
_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
_Q = rf"(?:{_MIX}|{_N}|{'|'.join(_WORDS)})"
_UNITS = r"[a-z]{2,24}"
_MONEY = re.compile(_M)
_FORBIDDEN = re.compile(r"\b(?:unless|except|not|minimum|maximum|at least|at most|up to|refund|rebate|tax|limit|cap|surcharge|discount|interest|overnight|free)\b")
@dataclass(frozen=True)
class Term:
    unit: str
    quantity: F
    rate: F

    @property
    def amount(self):
        return self.quantity * self.rate


def _unit(s):
    return s.removesuffix("s") if s.endswith("s") else s


def _match(c, rule, trace, values):
    """Every alternative must express the same number of currency amounts."""
    parsed = []
    n = len(values)
    for candidate in c:
        fields = re.split(r"\s*(?:,\s+|\band\b|;)\s*", candidate.strip())
        if len(fields) != n:
            return None
        ms = [re.fullmatch(rf"\$?\s*({_N})", x) for x in fields]
        if not all(ms):
            return None
        parsed.append(tuple((F(m[1].replace(",", "")), len(m[1].partition(".")[2])) for m in ms))
    places = [max(row[i][1] for row in parsed) for i in range(n)]
    rounded = tuple(F(int(v*10**p+F(1,2)), 10**p) for v,p in zip(values, places))
    hits = [i for i,row in enumerate(parsed) if tuple(v for v,_ in row) == rounded]
    if len(hits) != 1:
        return None
    return hits[0], "rate_ledger_"+rule, f"{trace}; half-up({places})", ",".join(map(str,rounded))


def _unit_ledger(q,c):
    if _FORBIDDEN.search(q) or not re.search(r"\b(?:total cost|total charge|total bill|cost of the rental|total rental cost)\b",q):
        return
    # A price/unit and a quantity/unit must bind one-to-one. Time-of-day,
    # blocks, tiers, thresholds and extra unbound numbers are not inferred.
    if re.search(r"\b(?:first|next|over|excess|after|before|tier|flat|included|weekly|monthly|annual|each|per person|per customer|per vehicle|plus|minus|waived|separate|different|increase|decrease|reduced|including)\b",q):
        return
    rates = list(re.finditer(rf"{_M}\s+per\s+({_UNITS})\b",q))
    if not rates or len(rates)!=q.count("$"):
        return
    by_unit = {}
    remainder = list(q)
    for m in rates:
        u = _unit(m[2])
        if u in by_unit:
            return
        by_unit[u] = _num(m[1])
        remainder[m.start():m.end()] = " "*(m.end()-m.start())
    remainder = "".join(remainder)
    quantities = {}
    for m in re.finditer(rf"(?<![\w.])({_Q})\s+({_UNITS})\b",remainder):
        u = _unit(m[2])
        if u not in by_unit or u in quantities:
            return
        quantities[u] = _num(m[1])
    if set(quantities)!=set(by_unit):
        return
    # Every standalone numeric amount must belong to a bound quantity.
    if len(re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?", remainder)) != len(re.findall(rf"(?<![\w.])({_N})\s+({_UNITS})\b", remainder)):
        return
    if "%" in q or "percent" in q:
        return
    terms = tuple(Term(u, quantities[u],r) for u,r in by_unit.items())
    return _match(c,"unit_sum", " + ".join(f"{t.quantity} {t.unit} * {t.rate} currency/{t.unit}" for t in terms), (sum(t.amount for t in terms),))


def _deductible(q,c):
    if _FORBIDDEN.search(q) or re.search(r"\b(?:coinsurance|premium|coverage limit|other insurance|multiple claims|per year)\b|%",q):
        return
    if not re.search(r"\b(?:paid|pay|payout|reimbursement)\b",q):
        return
    # Bind distinct losses/deductibles within individual question clauses.
    segments = [s.strip() for s in re.split(r"[?;]|\.\s+(?=how much|what|calculate|find)",q) if s.strip()]
    if not 1 <= len(segments) <= 5:
        return
    pairs = []
    for s in segments:
        ds = re.findall(rf"{_M}[- ]deductible\b|\bdeductible (?:of )?{_M}",s)
        losses = re.findall(rf"\b(?:a\s*)?(?:repair bill|covered loss|claim amount|repair cost|damage)\s+(?:of |is |was )?{_M}",s)
        if len(ds)!=1 or len(losses)!=1 or s.count("$")!=2:
            return
        pairs.append((_num(ds[0][0] or ds[0][1]),_num(losses[0])))
    return _match(c,"deductible","; ".join(f"max({loss}-{d},0)" for d,loss in pairs), tuple(max(F(0),loss-d) for d,loss in pairs))


def _price_relation(q,c):
    if _FORBIDDEN.search(q) or q.count("$")!=1:
        return
    rs = re.findall(_R,q)
    if len(rs)!=1:
        return
    money = _MONEY.search(q)
    if money is None:
        return
    p,r = _num(money[1]),_num(rs[0])/100
    if not 0<=r<=10:
        return
    # Different denominators are distinct typed relations, not synonyms.
    if (re.search(r"selling price.*(?:mark[ -]?up|mark[ -]?on)\s*(?:over|on)\s+cost",q)
            and re.search(r"(?:what (?:is|was)|find|calculate|determine).*\b(?:at cost|original cost|cost price)\b",q)
            and re.search(rf"(?:value|price).*?(?:was|is|of)\s*{_M}",q)):
        return _match(c,"reverse_markup",f"selling=cost*(1+{r}); cost={p}/(1+{r})",(p/(1+r),))
    if (re.search(rf"gross sales.*?{_M}",q)
            and re.search(rf"{_R}\s*of\s+the\s+net sales",q)
            and re.search(r"net sales\s*\+\s*returns and allowances\s*=\s*gross sales",q)
            and re.search(r"(?:find|calculate|determine|what (?:is|was))\s+the\s+net sales",q)):
        return _match(c,"reverse_gross",f"gross=net*(1+{r}); net={p}/(1+{r})",(p/(1+r),))


def _premium(q,c):
    if q.count("$")!=5 or re.search(r"\b(?:tax|fee|not|except|unless|limit|minimum|maximum|additional)\b",q):
        return
    rate=re.search(rf"premium rate.*?\bis\s*{_M}\s+per\s+{_M}",q)
    discount=re.search(rf"discount of\s+{_R}\s+of the premium if .*?policy containing (?:a )?{_M}[- ]deductible",q)
    requested=re.search(rf"(?:calculate|find|determine|what is) the premium for .*?policy for\s*{_M}\s+containing (?:a )?{_M}[- ]deductible",q)
    if not all((rate,discount,requested)) or not (rate.end()<=discount.start()<=discount.end()<=requested.start()):
        return
    price,basis=map(_num,rate.groups())
    reduction,threshold=map(_num,discount.groups())
    insured,deductible=map(_num,requested.groups())
    if threshold!=deductible or basis<=0 or not 0<=reduction<=100:
        return
    frac=reduction/100
    return _match(c,"premium",f"premium={insured}*{price}/{basis}*(1-{frac}); deductible condition matched",(insured*price/basis*(1-frac),))


def _overtime(q,c):
    if q.count("$")!=1 or re.search(r"\b(?:tax|deduction|bonus|not|except|unless|holiday|minimum|maximum)\b",q):
        return
    rate=re.search(rf"{_M} per hour",q)
    if not rate:
        return
    base=_num(rate[1])
    threshold=re.search(rf"(?:up to|over) ({_Q}) (?:hours?|per week)",q)
    if not threshold:
        return
    limit=_num(threshold[1])
    if limit<=0:
        return
    fixed=re.search(rf"({_MIX}|{_N}) time for work in excess of ({_Q}) hours",q)
    if fixed:
        multiple,again=map(_num,fixed.groups())
        total=re.search(rf"(?:pay|earnings) for a ({_Q})[- ]hour work week",q)
        if not total or again!=limit or multiple<1 or "up to" not in threshold[0]:
            return
        hours=_num(total[1])
        result=base*(min(hours,limit)+max(F(0),hours-limit)*multiple)
        return _match(c,"overtime",f"{base}*(min({hours},{limit})+max({hours}-{limit},0)*{multiple})",(result,))
    if "time and a half" in q and "double the regular rate" in q and "sunday" in q:
        time=re.search(rf"worked ({_Q}) hours during the regular week and ({_Q}) hours on sunday",q)
        if not time or "gross earnings" not in q or "over" not in threshold[0]:
            return
        regular,extra=map(_num,time.groups())
        result=base*(min(regular,limit)+F(3,2)*max(F(0),regular-limit)+2*extra)
        return _match(c,"overtime",f"{base}*(min({regular},{limit})+3/2*max({regular}-{limit},0)+2*{extra})",(result,))


def infer(question: str, choices: tuple[str,...]):
    if not isinstance(question,str) or not 1<=len(question)<=1200 or not isinstance(choices,tuple) or not 2<=len(choices)<=26:
        return None
    if "$" not in question or re.search(r"(?<!\w)[-−]\s*\d|[-−]\s*\$|\$\s*[-−]",question) or not all(isinstance(x,str) and 1<=len(x)<=160 for x in choices):
        return None
    q=" ".join(question.lower().split()).rstrip(" ?.")
    q=re.sub(r"(?<=\d)\s*percent\s*of\s*(?=the\b)"," percent of ",q)
    q=re.sub(r"(%)(?=[a-z])",r"\1 ",q)
    q=re.sub(r"\b(mark[ -]?(?:up|on))(?=over|on\b)",r"\1 ",q)
    q=re.sub(r"(?<=\d)(percent)(?=\b)",r" \1",q)
    # Repair a whitespace break inside a comma-separated thousands group, not
    # arbitrary missing digits. Require a complete standard currency token.
    q=re.sub(r"(?<=,)(\d{1,2}) +(\d{1,2})(?!\d)",lambda m: m[1]+m[2] if len(m[1]+m[2])==3 else m[0],q)
    try:
        if len(_MONEY.findall(q))!=q.count("$"):
            return None
        for solve in (_deductible,_unit_ledger,_price_relation,_premium,_overtime):
            p=solve(q,choices)
            if p is not None:
                return p
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None
