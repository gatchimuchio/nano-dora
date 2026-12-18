# SPDX-License-Identifier: Apache-2.0
"""Bounded commercial arithmetic and elementary monetary economics.

An ordinary bank discount on a note applies to the amount at maturity,
not to the amount advanced. An explicit issue date and sale date determine
the remaining days. These classroom conventions are carried in the witness.
No tabulated prices, names, or information from other observations are used.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from fractions import Fraction as F
from math import prod
import re

from mmlu_interest import _pick

_NUM = r"(?:\d{1,12}|\d{1,3}(?:,\d{3}){1,3})(?:\.\d{1,6})?"
_AMOUNT = re.compile(rf"\$ *({_NUM})(?!\d|[.,]\d)")
_RATE = re.compile(r"(?<![\d.+-])(\d{1,3}(?:\.\d{1,5})?|(?:\d{1,2} *)?\( *\d{1,2} */ *\d{1,2} *\)) *(?:%|percent\b)")
_MONTHS = ("january february march april may june july august september october "
           "november december").split()
_DATE = re.compile(r"\b(" + "|".join(_MONTHS) + r") (\d{1,2})(?!\d)(?:, (\d{4}))?")
_WORDS = "one two three four five six seven eight nine ten eleven twelve".split()
_TERM = re.compile(r"\b(\d{1,3}|" + "|".join(_WORDS) + r"|ninety)[ -](day|month)s?\b")
_ANSWER = tuple[int, str, str, str]


def _num(x):
    return F(x.replace(",", ""))


def _rate(x):
    if "(" in x:
        whole, part = x.split("(")
        fraction = F(part.rstrip(")").replace(" ", ""))
        if not 0 < fraction < 1:
            raise ValueError
        result = F(whole.strip() or "0") + fraction
    else:
        result = F(x)
    return result / 100


def _pick_econ(choices, key, derivation, value, rate=False):
    if rate and all(_RATE.fullmatch(s) for s in choices):
        if any("(" in s for s in choices):
            return _unique(choices, key, derivation, value, lambda s: _rate(_RATE.fullmatch(s)[1]))
    result = _pick(choices, key, derivation, value, rate)
    if result:
        index, _, trace, display = result
        return index, "economics_" + key, trace, display
    return None


def _dates(q):
    raw = _DATE.findall(q)
    if not raw:
        return []
    # Preserve explicit years. Without a year, use a common-year calendar.
    year = int(raw[0][2] or "2001")
    result = []
    for month, d, y in raw:
        month_number = _MONTHS.index(month) + 1
        if y:
            year = int(y)
        elif result and month_number < result[-1].month:
            year += 1
        result.append(date(year, month_number, int(d)))
    return result


def _term(match):
    n = match[1]
    return (int(n) if n.isdecimal() else 90 if n == "ninety" else _WORDS.index(n) + 1, match[2])


def _advance(start, term):
    n, unit = term
    if unit == "day":
        return start + timedelta(days=n)
    carry, m = divmod(start.month - 1 + n, 12)
    year = start.year + carry
    return date(year, m + 1, min(start.day, calendar.monthrange(year, m + 1)[1]))


def _calendar(q, c):
    dates = _dates(q)
    terms = [_term(t) for t in _TERM.finditer(q)]
    if len(dates) == 2 and not terms and re.search(r"how many days .* (?:from|between) ", q):
        n = (dates[1] - dates[0]).days
        if n > 0 and all(re.fullmatch(r"\d+ (?:total number of )?days?", s) for s in c):
            return _pick_econ(tuple(s.split()[0] for s in c), "elapsed",
                              f"ordinary elapsed days, {dates[1]} - {dates[0]}", F(n))
    if (len(dates) == len(terms) == 1 and
            re.search(r"date of maturity|maturity date|when is it due", q)):
        due = _advance(dates[0], terms[0])
        key = f"{_MONTHS[due.month-1]} {due.day}"
        if c.count(key) == 1:
            return (c.index(key), "economics_maturity",
                    f"{dates[0]} plus {terms[0]}, clip month end, calendar days", key)
    return None


def _discount(q, c, money, rates):
    if ("fee" in q and "collection fee" not in q) or re.search(r"waiv|commission|service charge|"
                                                             r"mortgage|withhold|late payment|default", q):
        return None
    if (len(money) != 1 or not rates or not re.search(r"\b(?:note|draft|loan)\b", q)
            or "discount" not in q or not re.search(r"proceeds|actually receive|how much did .* receive", q)
            or re.search(r"compound|renew|penalty|rebate|installment|per month|per day|grace", q)):
        return None
    # Reject unbound or reversed rate declarations rather than treating
    # the first percentage as a coupon just because it occurs first.
    rate_slots = list(_RATE.finditer(q))
    if not rate_slots or len(rate_slots) != len(rates):
        return None
    face = money[0]
    fee = F(0)
    if "fee" in q or "collection" in q:
        if not re.search(r"(?:collection fee|charge for collection)", q):
            return None
        slot = rate_slots.pop()
        if not (re.match(r" (?:collection fee|charge for collection)", q[slot.end():])
                or q[:slot.start()].endswith("collection fee of ")):
            return None
        fee, rates = rates[-1], rates[:-1]
    if len(rates) not in (1, 2) or not all(0 <= r < 1 for r in (*rates, fee)):
        return None
    if len(rates) == 2 and not re.search(
            r"\bdiscounted\b|\bdiscount rate\b", q[rate_slots[0].end():rate_slots[1].start()]):
        return None
    discount = rates[-1]
    coupon = rates[0] if len(rates) == 2 else F(0)
    if "noninterest" in q or "non-interest" in q:
        if coupon:
            return None
    elif len(rates) == 1 and "interest" in q:
        return None
    if len(rates) == 2 and not re.search(r"interest|at \d|% note", q):
        return None

    basis = 365 if "365-day year" in q else 360
    dates = _dates(q)
    terms = list(_TERM.finditer(q.replace("365-day year", " " * len("365-day year"))))
    remaining = None
    if terms and re.match(r" before (?:it was due|maturity|the due date)", q[terms[-1].end():]):
        remaining, unit = _term(terms.pop())
        if unit != "day" or len(dates) > 1:
            return None
    if not terms and len(dates) == 2 and " due " in q and "non-interest" in q:
        remaining = (dates[0] - dates[1]).days
    if len(terms) > 1 or (not terms and coupon):
        return None
    total = F(0)
    if terms:
        n, unit = _term(terms[0])
        total = F(n, basis if unit == "day" else 12)
        if len(dates) == 2 and remaining is None and dates[0] <= dates[1]:
            maturity = _advance(dates[0], (n, unit))
            remaining = (maturity - dates[1]).days
        elif (len(dates) == 3 and remaining is None and "dated" in q and "due" in q
              and _advance(dates[0], (n, unit)) == dates[1] and dates[0] <= dates[2]):
            remaining = (dates[1]-dates[2]).days
        elif len(dates) == 0 and "loan" in q and not coupon and unit == "day":
            remaining = n
        elif len(dates) == 0 and "a month after" in q and unit == "month":
            remaining = (n - 1) * 30
    if remaining is None or remaining < 1 or (total and remaining > total * 366 + 3):
        return None
    maturity_value = face * (1 + coupon * total)
    value = maturity_value * (1 - discount * remaining / basis - fee)
    if value <= 0:
        return None
    trace = (f"ordinary bank discount ACT/{basis}, calendar default common year; "
             f"dates={dates}; maturity={face}*(1+{coupon}*{total}); net={maturity_value}"
             f"*(1-{discount}*{remaining}/{basis}-{fee})")
    return _pick_econ(c, "proceeds", trace, value)


def _business(q, c, money, rates):
    if len(money) == 1 and not rates and "circulation" in q and re.search(r"agate line|cost per thousand", q):
        m = re.search(rf"circulation (?:of |is )?({_NUM})( million)?(?![\d,])", q)
        if m and re.search(r"milline *rate|cost per thousand", q):
            circulation = _num(m[1]) * (1000000 if m[2] else 1)
            unit = 1000 if "cost per thousand" in q else 1000000
            return _pick_econ(c, "advertising", f"{money[0]}*{unit}/{circulation}",
                              money[0] * unit / circulation)
    if len(money) == 3 and not rates and "fixed costs" in q and "profit" in q and "per day" not in q:
        m = re.search(r"sell ([0-9,]+) ", q)
        if m and "at a cost of" in q and q.index("fixed costs") < q.index("at a cost of") < m.start():
            fixed, cost, price = money
            count = _num(m[1])
            return _pick_econ(c, "profit", f"({price}-{cost})*{count}-{fixed}", (price-cost)*count-fixed)
    if "monthly payments" in q and re.search(r"financ(?:ing|e) charge", q):
        m = re.search(r"(\d{1,3}) monthly payments of \$", q)
        if m and "down" in q and q.index("down") < m.start():
            if len(money) == 3 and not rates:
                cash, down, payment = money
            elif len(money) == 2 and len(rates) == 1 and "% down" in q:
                cash, payment = money
                down = cash*rates[0]
            else:
                return None
            n = int(m[1])
            return _pick_econ(c, "financing_charge", f"{down}+{n}*{payment}-{cash}", down+n*payment-cash)
    if len(money) == 2 and not rates and "finance" not in q:
        a, b = money
        if "markup based on the selling price" in q and "sells for" in q and "costs" in q:
            if q.index("costs") < q.index("sells for"):
                a, b = b, a
            return _pick_econ(c, "margin", f"margin on sales=({a}-{b})/{a}", (a-b)/a, True)
        if "originally priced" in q and re.search(r"percent of (?:the )?mark(?:up|down)", q):
            if ("markdown" in q and b < a) or ("markup" in q and b > a and "original price" in q):
                return _pick_econ(c, "relative_price", f"|{b}-{a}|/{a}", abs(b-a)/a, True)
        if "selling for" in q and "annual dividend" in q and "yield" in q:
            price, div = (a, b) if q.index("selling for") < q.index("annual dividend") else (b, a)
            return _pick_econ(c, "dividend_yield", f"annual dividend/price={div}/{price}",
                              div/price, True)
    if len(money) == len(rates) == 1:
        p, r = money[0], rates[0]
        if re.search(r"commission on all sales", q) and re.search(r"what were .* sales", q):
            return _pick_econ(c, "commission", f"commission/rate={p}/{r}", p/r)
        if "net income" in q and "income before taxes" in q and "tax" in q and r < 1:
            return _pick_econ(c, "pretax", f"net/(1-tax)={p}/(1-{r})", p/(1-r))
        if "preferred share" in q and "dividends" in q and "intrinsic value" in q and "per year" in q:
            return _pick_econ(c, "perpetuity", f"constant perpetual dividend={p}, return={r}", p/r)
    if len(money) == 1 and len(rates) == 2 and all(0 <= r < 1 for r in rates):
        if "discounts" in q and "net price" in q and "list" in q:
            return _pick_econ(c, "net_price", f"successive discounts {rates} on {money[0]}",
                              money[0] * prod(1-r for r in rates))
        if "marked down" in q and "sales tax" in q and "total price" in q:
            reduction, tax = rates if q.index("marked down") < q.index("sales tax") else rates[::-1]
            return _pick_econ(c, "taxed_sale", f"{money[0]}*(1-{reduction})*(1+{tax})",
                              money[0]*(1-reduction)*(1+tax))
    m = re.search(r"chain discount of (\d{1,2}(?:-\d{1,2}){1,6})%", q)
    if m and "equivalent single discount" in q:
        factors = [1-F(int(n),100) for n in m[1].split("-")]
        return _pick_econ(c, "chain_discount", f"1-product{factors}", 1-prod(factors), True)
    return None


def _unique(c, key, trace, value, parse):
    hits = [i for i, s in enumerate(c) if parse(s) == value]
    if len(hits) == 1:
        return hits[0], "economics_" + key, trace, str(value)
    return None


def _cash(text):
    m = _AMOUNT.fullmatch(text)
    return _num(m[1]) if m else None


def _bank(q, c, money, rates):
    if "reserve ratio" not in q and "reserve requirement" not in q:
        return None
    if len(rates) == 1:
        r = rates[0]
    elif not rates and (m := re.search(r"reserve ratio (?:is|=) (0?\.\d+)", q)):
        r = F(m[1])
    else:
        return None
    if not 0 < r <= 1:
        return None
    if (len(money) == 2 and "excess reserves" in q and "total deposits" in q
            and re.search(r"reserves (?:=|are) \$", q)):
        deposits, reserves = money
        if q.index("reserves ") < q.index("total deposits"):
            return None
        return _unique(c, "reserves", f"actual - required = {reserves}-{deposits}*{r}",
                       reserves-deposits*r, _cash)
    if len(money) == 2 and "in deposits" in q and "made loans" in q and "banking system" in q:
        deposits, loans = money
        free = deposits*(1-r)-loans
        if free < 0 or q.index("in deposits") > q.index("made loans"):
            return None

        def parse(text):
            parts = text.split(" and ")
            if len(parts) == 2:
                return tuple(_cash(s) for s in parts)
            return None
        return _unique(c, "loan_expansion", f"residual={deposits}*(1-{r})-{loans}; multiplier=1/{r}",
                       (free, free/r), parse)
    if len(money) != 1:
        return None
    v = money[0]
    if "maximum amount of money created" in q and "customer deposits" in q:
        return _pick_econ(c, "net_deposits", f"full redeposit net of original currency={v}*(1/{r}-1)",
                          v*(1/r-1))
    if "deposit" in q and re.search(r"maximum amount (?:it|the bank) can lend", q):
        return _unique(c, "loan_limit", f"one bank, all other balances fixed: {v}*(1-{r})",
                       v*(1-r), _cash)
    if "demand deposit multiplier" in q and "total addition to demand deposits" in q:
        def pair(text):
            m = re.fullmatch(r"([0-9.]+) and (.+)", text)
            return (F(m[1]), _cash(m[2])) if m else None
        return _unique(c, "deposit_multiplier", f"full redeposit multiplier=1/{r}, amount={v}/{r}",
                       (1/r, v/r), pair)
    if "money supply" in q and "open market" in q and re.search(r"\bfed\b|central bank", q):
        sell = bool(re.search(r"\b(?:sells|sale)\b", q))
        buy = bool(re.search(r"\b(?:buys|purchase)\b", q))
        if buy == sell:
            return None
        units = {"": 1, " million": 10**6, " billion": 10**9}
        unit = re.search(r"\$ *" + _NUM + r"( million| billion)?", q)[1] or ""
        change = (-v if sell else v)*units[unit]/r

        def amount(text):
            m = re.fullmatch(r"(increase|decrease) by (\$[\d.,]+)( million| billion)?", text)
            if m and _cash(m[2]) is not None:
                return (1 if m[1] == "increase" else -1)*_cash(m[2])*units[m[3] or ""]
            m = re.fullmatch(r"(\$[\d.,]+)( million| billion)? (increase|reduction)", text)
            if m and _cash(m[1]) is not None:
                return (1 if m[3] == "increase" else -1)*_cash(m[1])*units[m[2] or ""]
            return None
        return _unique(c, "open_market", f"full redeposit change in reserves={change*r}, multiplier=1/{r}",
                       change, amount)
    return None


def _demand(q, c):
    if m := re.search(r"cross-price elasticity of demand is (negative|positive|zero)", q):
        relation = {"negative":"complements", "positive":"substitutes", "zero":"independent"}
        return _unique(c, "cross_elasticity", f"sign of dQ_A/dP_B: {m[1]}", relation[m[1]], str)
    if m := re.fullmatch(r"in which of the following situations would there be (inelastic|elastic) demand", q):
        def elasticity(text):
            t = re.fullmatch(r"an? (\d+)% price (increase|decrease) results in an? (\d+)% "
                             r"(increase|decrease) in the quantity demanded", text)
            if t and t[2] != t[4] and 0 < int(t[1]) < 100 and 0 < int(t[3]) < 100:
                e = F(int(t[3]), int(t[1]))
                return "elastic" if e > 1 else "inelastic" if e < 1 else "unit"
            return None
        return _unique(c, "elasticity", "compare absolute quantity change % / price change % with 1",
                       m[1], elasticity)
    if m := re.search(r"price elasticity of demand (?:for the product )?to be ([0-9.]+)\. to raise total revenue", q):
        e = F(m[1])
        if e > 0 and e != 1:
            direction = "decrease" if e > 1 else "increase"
            kind = "elastic" if e > 1 else "inelastic"
            return _unique(c, "revenue", f"sign of d(PQ)/dP = sign(1-{e})",
                           f"{direction} price as demand is {kind}", str)
    if "demand" in q and re.search(r"\belastic or inelastic\b|is the demand for", q):
        prices = re.findall(r"(\d+) cents", q)
        quantities = re.findall(r"(\d+) [a-z ]{1,25}per (?:day|week)", q)
        if len(quantities) == 1 and (later := re.search(r"sales will (?:increase|decrease) to (\d+) ", q)):
            quantities.append(later[1])
        if not prices:
            prices = _AMOUNT.findall(q)
        if len(prices) == len(quantities) == 2:
            a, b = map(_num, prices)
            x, y = map(_num, quantities)
            if (a-b)*(x-y) < 0 and min(a,b,x,y) > 0:
                e = abs((y-x)*(a+b)/((b-a)*(x+y)))
                value = "elastic" if e > 1 else "inelastic" if e < 1 else "unit elastic"
                def name(text):
                    return re.sub(r"^the demand for [a-z ]+ is ", "", text)
                return _unique(c, "midpoint", f"|({y}-{x})*({a}+{b})/(({b}-{a})*({x}+{y}))|={e}",
                               value, name)
    return None


def _macro(q, c, money, rates):
    if m := re.fullmatch(r"if the cpi goes (to|from) (\d+) (from|to) (\d+) then prices have", q):
        if m[1] == m[3]:
            return None
        a, b = F(m[2]), F(m[4])
        if m[1] == "to":
            a,b = b,a
        def signed(text):
            p = re.fullmatch(r"(fallen|risen) ([\d.]+) percent", text)
            return F(p[2])*(1 if p[1] == "risen" else -1) if p else None
        return _unique(c, "cpi", f"100*({b}-{a})/{a}", 100*(b-a)/a, signed)
    if len(money) == 1 and len(rates) == 1 and "real balances" in q and "inflation" in q:
        m = re.search(r"after (\d{1,2}) years in terms of current prices", q)
        if m and "per year" in q and "cash balances" in q:
            return _pick_econ(c, "purchasing_power", f"cash / price growth = {money[0]}/(1+{rates[0]})^{m[1]}",
                              money[0]/(1+rates[0])**int(m[1]))
    if (len(money) == 1 and "total increase" in q and "real gdp" in q
            and (m := re.search(r"marginal propensity to consume (?:in [a-z]+ )?is (0\.\d+)", q))):
        rate = F(m[1])
        return _pick_econ(c, "multiplier", f"autonomous spending; no leakage except saving: {money[0]}/(1-{rate})",
                          money[0]/(1-rate))
    if (len(money) == 2 and money[0] == money[1] and "save" in q
            and "marginal propensity to save = marginal propensity to consume" in q and "extra" in q):
        return _pick_econ(c, "equal_propensities", f"MPS+MPC=1, MPS=MPC, saving={money[0]}/2", money[0]/2)
    if len(money) == 2 and "calculate gdp" in q and "only two goods" in q:
        units = re.findall(r"(\d+) ([a-z]+) are produced", q)
        if len(units) == 2:
            p, t = money
            a, b = (int(v[0]) for v in units)
            return _pick_econ(c, "nominal_output", f"sum price times production: {p}*{a}+{t}*{b}", p*a+t*b)
    return None


def _policy(q, c):
    """Short-run textbook signs for an isolated monetary or fiscal shock."""
    policy = re.search(r"\b(expansionary|contractionary) (monetary|fiscal) policy\b", q)
    rate_shock = re.search(r"\breal interest rate (?:in a country )?(rises|falls)\b", q)
    if (bool(policy) == bool(rate_shock) or
            re.search(r"long.run|fixed exchange|peg(?:ged)?|liquidity trap|fully employed", q)):
        return None
    if policy:
        if q.count("policy") != 1:
            return None
        activity = 1 if policy[1] == "expansionary" else -1
        interest = activity if policy[2] == "fiscal" else -activity
    else:
        interest = 1 if rate_shock[1] == "rises" else -1
        activity = None
    signs = {
        "nominal interest rate": interest,
        "interest rate": interest,
        "private investment": -interest,
        "demand for currency": interest,
        "value of currency": interest,
        "net exports": -interest,
    }
    if activity is not None:
        signs.update({"aggregate demand": activity, "output": activity,
                      "domestic output": activity, "price level": activity,
                      "unemployment rate": -activity})
        if policy[2] == "monetary":
            signs["discount rate"] = -activity

    # Read the paired variable names from a table header, so reordering the
    # columns reorders the expected signs as well.
    var = "|".join(sorted(signs, key=len, reverse=True))
    pattern = re.compile(rf"\b({var})\b")
    directions = {"increase": 1, "decrease": -1, "appreciate": 1, "depreciate": -1}
    if "?" in q:
        if q.count("?") != 1:
            return None
        header = q.partition("?")[2].strip()
        names = pattern.findall(header)
        if (not 2 <= len(names) <= 6 or len(set(names)) != len(names)
                or pattern.sub("", header).strip(" ,")):
            return None

        def parse(text):
            tokens = text.replace(",", " ").split()
            if len(tokens) != len(names):
                return None
            return tuple(directions.get(t.removesuffix("s")) for t in tokens)

        wanted = tuple(signs[name] for name in names)
        return _unique(c, "policy_signs", f"short-run isolated shock; rates={interest}; "
                       f"flexible currency, static trade elasticities; capital inflow follows rates; "
                       f"activity={activity}; columns={names}", wanted, parse)

    if policy and q.endswith("policy is designed to"):
        def holds(text):
            clauses = re.findall(rf"(increase|decrease) (?:the )?({var})\b", text)
            if not clauses or re.sub(rf"(?:increase|decrease) (?:the )?(?:{var})\b", "", text).strip(" ,") not in ("and", ""):
                return False
            return len(clauses) >= 2 and all(signs[v] == directions[d] for d, v in clauses)
        return _unique(c, "policy_channel", f"rates={interest}, investment={-interest}, "
                       f"short-run activity={activity}, unemployment={-activity}", True, holds)
    return None


def infer(question: str, choices: tuple[str,...]) -> _ANSWER | None:
    if (not isinstance(question, str) or not 1 <= len(question) <= 420
            or not isinstance(choices, tuple) or not 2 <= len(choices) <= 26
            or not all(isinstance(s, str) and 1 <= len(s) <= 240 for s in choices)):
        return None
    q = " ".join(question.lower().split()).rstrip(" .?")
    guard = (q.replace("(not a leap year)", "").replace("does not change", "preserves")
             .replace("cross-price elasticity of demand is negative", "cross elasticity"))
    if (re.search(r"\b(?:except|instead|exclude|unless|negative|never|not|ignore|multiple|no|"
                  r"floating|foreign fees?|tax-exempt|other charges)\b", guard)
            or re.search(r"-\s*\$|\$\s*-", q)):
        return None
    c = tuple(" ".join(s.lower().split()).rstrip(" .") for s in choices)
    try:
        if "policy" in q or "real interest rate" in q:
            return _policy(q, c)
        if "?" in q:
            return None
        if "demand" in q and ("elastic" in q or "price" in q):
            if "income elasticity" in q and "growth rate" in q:
                m = re.search(r"income elasticity .*? is (\d+(?:\.\d+)?)", q)
                g = re.search(r"increasing *at a rate of (\d+(?:\.\d+)?)% per year", q)
                if m and g and q.endswith("real income") and all(s.endswith("% per year") for s in c):
                    return _pick_econ(tuple(s.removesuffix(" per year") for s in c), "income_growth",
                                      f"constant elasticity: growth={g[1]}%/{m[1]}", F(g[1])/100/F(m[1]), True)
            return _demand(q, c)
        if not re.search(r"\d", q):
            return None
        if "chain discount" in q and q.count("%") == 1 and "$" not in q:
            return _business(q, c, [], [])
        money = [_num(n) for n in _AMOUNT.findall(q)]
        if len(money) != q.count("$") or any(p <= 0 for p in money):
            return None
        q = q.replace("dis-counted", "discounted")
        rates = [_rate(x) for x in _RATE.findall(q)]
        if len(rates) != q.count("%") + len(re.findall(r"\bpercent\b(?! of| markup)", q)):
            return None
        q = q.replace("re-serve", "reserve")
        if re.search(r"\b(?:loan|note|draft)\b", q) and "reserve ratio" not in q:
            return _calendar(q, c) or _discount(q, c, money, rates)
        if "reserve" in q:
            return _bank(q.replace("re-quired", "required"), c, money, rates)
        return _macro(q, c, money, rates) or _business(q, c, money, rates)
    except (ZeroDivisionError, ValueError, OverflowError):
        return None
