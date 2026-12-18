"""Bounded textbook accounting, economics, payroll and trade calculations.

Extract typed slots from the whole prompt. A rule consumes the entire sentence
frame (including the question) before using a slot. Values and candidate order
are not part of the grammar. No dates, tax schedules or outside prices are
inferred. Dollar values are in base units, rates are dimensionless.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import prod
import re

Result = tuple[int, str, str, str]
_NUM = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,4}(?:\.[0-9]{1,10})?|[0-9]{1,15}(?:\.[0-9]{1,10})?|\.[0-9]{1,10})"
_SCALE = {"": 1, "million": 10**6, "billion": 10**9, "trillion": 10**12}
_WORDS = "one two three four five six seven eight nine ten eleven twelve".split()
_TERM = re.compile(r"\b(" + "|".join(_WORDS) + r")(?=[ -](?:years?\b|months?\b|percent\b))")
_TOKEN = re.compile(
    rf"(?P<currency>\$ *)?(?P<number>{_NUM})"
    r"(?: *(?P<unit>percent\b|%|million\b|billion\b|trillion\b))?")
_MIXED = re.compile(r"(?<![\d.])([0-9]{1,3}) *\( *([0-9]{1,3}) */ *([0-9]{1,3}) *\) *(?=%)")
_PARTY = r"[a-z][a-z',. -]{0,80}?"


def _tokens(question):
    if any(c in question for c in "@#") or re.search(r"[−–-] *(?:\$|[0-9])", question):
        raise ValueError
    q = " ".join(question.lower().replace("’", "'").split()).rstrip("?. ")
    if re.search(r"\b(?:not|unless|except|never|neither|excluding|incorrect|omit|ignoring|without)\b", q):
        raise ValueError
    q = re.sub(r"\b(?:suppose|assume)(?: that)? ", "", q, count=1) if q.startswith(("suppose ", "assume ")) else q
    for a, b in (("re-serve", "reserve"), ("re-quired", "required"), ("ex-cess", "excess"),
                 ("ex-pand", "expand"), ("per-cent", "percent"),
                 ("whatis", "what is"), ("isthe", "is the"), ("andthe", "and the"),
                 ("liabilitiesof", "liabilities of"), ("ofstock", "of stock"),
                 ("com-mission", "commission"), ("currentratio", "current ratio"),
                 ("of$", "of $"), ("is$", "is $"), ("was$", "was $")):
        q = q.replace(a, b)
    q = re.sub(r"(\$ *[0-9]+)m\b", r"\1 million", q)
    # Recover a joined article, noun and copula only in an explicit cost clause.
    q = re.sub(r"\bthe cost of the([a-z]{3,24})is (?=\$)", r"the cost of the \1 is ", q)
    q = _TERM.sub(lambda m: str(_WORDS.index(m[1])+1), q)

    def fraction(m):
        a, b, c = map(int, m.groups())
        if not b < c or 10000 % c:
            raise ValueError
        return f"{a}.{b*10000//c:04d}"
    q = _MIXED.sub(fraction, q)
    values = []

    def slot(m):
        value = F(m["number"].replace(",", ""))
        unit = m["unit"] or ""
        if unit in {"percent", "%"}:
            if m["currency"]:
                raise ValueError
            values.append(value/100)
            return "%"
        values.append(value * _SCALE[unit])
        return "@" if m["currency"] else "#"

    frame = _TOKEN.sub(slot, q)
    # Markers must correspond exactly to observed, typed values.
    if sum(frame.count(c) for c in "@#%") != len(values) or re.search(r"[0-9]", frame):
        raise ValueError
    return frame, values


_UNITS = {
    "times": ("", "times", "times per year", "time per year"), "share": ("", "per share"), "each": ("", "each"),
    "rate": ("%", "percent"), "money": ("",), "number": ("",),
}
_CHOICE = re.compile(rf"(-?) *(\$?) *({_NUM})(?: *(million|billion|trillion))? *([a-z% ]*)")


def _select(choices, formula):
    rule, value, units, facts = formula
    parsed, scale = [], 0
    for c in choices:
        clean = " ".join(c.lower().strip().rstrip(".").split())
        clean = re.sub(r"(\$ *[0-9]+)m\b", r"\1 million", clean)
        m = _CHOICE.fullmatch(clean)
        if not m or (m[5] not in _UNITS[units] and not (units == "rate" and not m[5] and "." in m[3])):
            return None
        if (m[2] or m[4]) and units not in ("money", "share", "each"):
            return None
        factor = _SCALE[m[4] or ""] * (F(1, 100) if units == "rate" and m[5] else F(1))
        amt = F(m[3].replace(",", "")) * factor
        parsed.append(-amt if m[1] else amt)
        scale = max(scale, F(10**len(m[3].partition(".")[2]), 1)/factor)
    if units == "rate" and not any("%" in c or "percent" in c.lower() for c in choices):
        return None
    # A unique amount at the finest precision present in the answer set.
    rounded = F(int(abs(value)*scale + F(1, 2)), 1)/scale
    if value < 0:
        rounded = -rounded
    if parsed.count(rounded) != 1:
        return None
    return parsed.index(rounded), "applied_"+rule, f"{facts}; unit={units}, half-up step={1/scale}", str(rounded)


def _account(q, v):
    party = _PARTY
    if re.fullmatch(rf"{party} (?:has|shows) (?:total )?assets of @,? (?:and )?(?:total )?liabilities of @\. "
                    rf"if {party} has (?:only )?# shares of (?:common )?stock outstanding, what is the book value per share", q):
        a, l, n = v
        if n.denominator == 1:
            return "book_value", (a-l)/n, "share", f"(assets {a}-liabilities {l})/{n} common shares"
    if re.fullmatch(rf"what is the capital of {party} that has total assets of @, total liabilities of @"
                    r"(?:, and an income of @ for # years?)?", q):
        a, l = v[:2]
        return "equity", a-l, "money", f"assets {a}-liabilities {l} at reporting date"
    if re.fullmatch(rf"{party} has current assets of @, current liabilities of @(?:, and capital of @)?\. "
                    r"what is (?:their|its|the) current ratio", q):
        a, l = v[:2]
        return "current_ratio", a/l, "number", f"current assets {a}/current liabilities {l}"
    if re.fullmatch(rf"{party} is (?:currently )?trading at @ per share,? and earnings per share (?:are|is) "
                    r"(?:calculated as )?@\. what is the (?:p/e|price to earnings) ratio", q):
        p, eps = v
        return "price_earnings", p/eps, "number", f"market price {p}/EPS {eps}"
    if re.fullmatch(rf"what are the earnings per share of {party} showing a profit to common shareholders of @,? "
                    rf"if {party} has # shares of stock outstanding", q) or re.fullmatch(
            rf"{party} shows a profit to common shareholders of @\. if {party} has # shares of stock "
            rf"outstanding, what is ?{party} earnings per share", q):
        earnings, shares = v
        if shares.denominator == 1:
            return "earnings", earnings/shares, "share", f"common earnings {earnings}/{shares} shares"
    if re.fullmatch(rf"{party} (?:has|had) an? % return on (?:total )?assets of @ and a net profit margin of %\. "
                    r"what (?:are|were) (?:its|the) sales", q):
        roa, assets, margin = v
        return "roa", roa*assets/margin, "money", f"(ROA {roa}*assets {assets})/margin {margin}"
    if re.fullmatch(rf"{party} (?:has|had) an? % return on (?:total )?assets and an asset turnover of #:#\. "
                    rf"what (?:is|was) {party} profit margin on sales", q):
        roa, sales, assets = v
        if assets:
            return "margin", roa*assets/sales, "rate", f"ROA {roa}/turnover ({sales}/{assets})"
    if re.fullmatch(rf"{party} has income after tax of @, interest expense of @(?: for the year)?, "
                    rf"depreciation expense of @, and an? % tax rate\. what is {party} times-interest-earned ratio", q):
        net, interest, _, tax = v
        if tax < 1:
            return "coverage", (net/(1-tax)+interest)/interest, "number", f"EBIT=net {net}/(1-{tax})+{interest}; EBIT/{interest}"
    if re.fullmatch(rf"(?:the following information pertains to {party}: )?inventory at beginning of year @ "
                    rf"inventory at year end @ cost of goods sold during the year @ what was {party} inventory turnover for the year", q):
        start, end, cogs = v
        return "turnover", 2*cogs/(start+end), "times", f"COGS {cogs}/mean inventory({start},{end})"
    if re.fullmatch(rf"(?:the following entries appeared in the ledgers of {party}: )?beginning inventory purchases "
                    rf"ending inventory = @ = @ = @ find {party} rate of inventory turnover", q):
        start, purchases, end = v
        if start+purchases >= end:
            return "turnover", 2*(start+purchases-end)/(start+end), "times", f"({start}+{purchases}-{end})/mean({start},{end})"
    if re.fullmatch(rf"{party} had a beginning inventory of @, [a-z]+ #, #\. during the year, purchases amounted to @, "
                    r"net sales to @\. assuming that the gross profit rate is % of the net sales, what is the "
                    r"ending inventory using the gross profit method of inventory evaluation", q):
        start, _, _, purchases, sales, margin = v
        if margin <= 1 and start+purchases >= sales*(1-margin):
            return "inventory", start+purchases-sales*(1-margin), "money", f"inventory {start}+purchases {purchases}-sales {sales}*(1-{margin})"
    if re.fullmatch(rf"{party} sells for @\. the net profit is %, and the operating expenses are %\. "
                    rf"find the gross profit on {party}", q):
        price, net, opex = v
        if net+opex <= 1:
            return "gross_profit", price*(net+opex), "money", f"both as share of sales {price}: net {net}+operating expenses {opex}"


def _economy(q, v):
    q = q.removeprefix("if ").replace("gross domestic product", "gdp")
    q = re.sub(r" +(?:equals|=|is) +", " is ", q+" ").strip()
    if re.fullmatch(r"nominal gdp is @ and real gdp is @ (?:then )?(?:the )?gdp deflator is", q):
        nominal, real = v
        return "deflator", 100*nominal/real, "number", f"index(100)={nominal}/{real}*100"
    if re.fullmatch(r"nominal gdp is @ and (?:the )?(?:gdp deflator|price index) is # (?:then )?real gdp is", q):
        nominal, index = v
        return "real", nominal*100/index, "money", f"nominal {nominal}*100/index {index}"
    if re.fullmatch(r"real gdp is @ and (?:the )?(?:gdp deflator|price index) is # (?:then )?nominal gdp is", q):
        real, index = v
        return "nominal", real*index/100, "money", f"real {real}*index {index}/100"
    if re.fullmatch(r"(?:in the base year, )?gnp is @\. since the base year, money gnp has increased @ "
                    r"while real gnp has increased @\. what is the current price index", q):
        base, nom, real = v
        return "index", 100*(base+nom)/(base+real), "number", f"100*({base}+{nom})/({base}+{real})"
    if re.fullmatch(r"(?:# )?g[nd]p is @ and the (?:average )?money supply (?:is|was) @, what "
                    r"(?:is|was) the (?:income )?velocity of money", q) or re.fullmatch(
            rf"the total value of all transactions in {_PARTY} is @ and the money supply is @\. calculate the velocity of money", q):
        aggregate, money = v[-2:]
        return "velocity", aggregate/money, "times", f"transactions {aggregate}/money {money}"
    if re.fullmatch(r"g[nd]p is @ and the velocity of money is #, what is the money supply", q):
        aggregate, velocity = v
        return "money", aggregate/velocity, "money", f"aggregate {aggregate}/velocity {velocity}"
    if re.fullmatch(r"when capital consumption in an economy is @, and the gnp is @, what is the nnp", q):
        depreciation, gross = v
        return "net_output", gross-depreciation, "money", f"GNP {gross}-depreciation {depreciation}"
    if re.fullmatch(r"real gdp per capita was @ in # and @ in # then (?:the amount of economic growth is|"
                    r"we conclude that the standard of living has increased)", q):
        base, first, final, last = v
        if last > first:
            return "growth", final/base-1, "rate", f"relative growth {first} to {last}: {final}/{base}-1"
    if re.fullmatch(r"the full-employment gdp is @, and the actual gdp is @\. the marginal propensity to consume is #\. "
                    r"when inflation is ignored, what increase in government expenditures is necessary to produce full employment", q):
        potential, actual, mpc = v
        if potential >= actual and mpc < 1:
            return "spending_gap", (potential-actual)*(1-mpc), "money", f"simple multiplier: ({potential}-{actual})*(1-{mpc})"
    if re.fullmatch(r"by how much must investment rise to bring about an? @m? change in income if mpc is #", q):
        amount, mpc = v
        if mpc < 1 and "@m" not in q:
            return "investment_gap", amount*(1-mpc), "money", f"simple multiplier: {amount}*(1-{mpc})"
    if re.fullmatch(r"the marginal propensity to consume is #,? what is the largest total increase in gdp "
                    r"that can result from @ of new spending", q):
        mpc, amount = v
        if mpc < 1:
            return "multiplier", amount/(1-mpc), "money", f"simple multiplier: {amount}/(1-{mpc})"
    if re.fullmatch(r"@ of new autonomous private investment were added to an economy with a marginal propensity "
                    r"to consume of #,? by how much would aggregate demand shift to the right", q):
        amount, mpc = v
        if mpc < 1:
            return "multiplier", amount/(1-mpc), "money", f"simple multiplier: {amount}/(1-{mpc})"
    if re.fullmatch(r"calculate (?:the )?gdp using the total expenditure approach: (?:[a-z() ]+ \| @ )+"
                    r"what is the gdp \(in billions\)", q):
        names = re.findall(r"([a-z() ]+) \| @", q)
        if len(names) != len(v):
            return None
        labels = [x.strip().removeprefix("(gross private) ") for x in names]
        coeff = {"consumption expenditures": 1, "investments expenditures": 1,
                 "government expenditures": 1, "exports": 1, "imports": -1,
                 "taxes": 0, "wages and salaries": 0}
        if (len(labels) == len(set(labels)) and set(labels) <= set(coeff)
                and all(k in labels for k in coeff if coeff[k])):
            total = sum(coeff[k]*n for k, n in zip(labels, v))
            return "spending", total/10**9, "number", "GDP=C+I+G+X-M in billions: "+str(dict(zip(labels, map(str,v))))
    cost = re.fullmatch(
        r"(?:(?:a |the )?(?:single )?(?:firm|monopolist)(?: monopolizes the entire market for [a-z]+ and)?) "
        r"can produce at constant average and marginal costs of ac is mc is #\. (?:originally, )?the firm faces a "
        r"market demand curve given by q is # - p\. calculate the (profit-maximizing price for the firm|"
        r"consumer surplus obtained by consumers under perfect competition \(where price is marginal cost\))", q)
    if cost:
        mc, intercept = v
        if intercept > mc:
            if cost[1].startswith("profit"):
                return "monopoly", (mc+intercept)/2, "number", f"MR=MC, P=({mc}+{intercept})/2"
            return "surplus", (intercept-mc)**2/2, "number", f"P=MC, triangle ({intercept}-{mc})^2/2"


def _bank(q, v):
    q = q.replace("commercial bank", "bank").replace("required reserve ratio", "reserve ratio")
    if re.fullmatch(r"a bank has deposits of @ and has made loans and investments of @\. "
                    r"assume also that deposits are its only source of reserves\. if the reserve ratio is %, "
                    r"how much are its excess reserves", q):
        deposits, loans, ratio = v
        if ratio <= 1 and loans <= deposits:
            return "excess", deposits*(1-ratio)-loans, "money", f"deposits {deposits}*(1-{ratio})-loans {loans}"
    if re.fullmatch(r"a bank has made a total of @ in loans and still has excess reserves of @\. "
                    r"if the reserve ratio is %, how much must the bank's demand deposit liabilities be\? "
                    r"assume that other liabilities and net worth are just matched by assets other than loans and reserves", q):
        loans, excess, ratio = v
        if ratio < 1:
            return "deposits", (loans+excess)/(1-ratio), "money", f"(loans {loans}+excess {excess})/(1-{ratio})"
    if re.fullmatch(r"a bank has @ in deposits,? and @ in excess reserves\. if the reserve ratio is %, "
                    r"what are the bank's actual reserves", q):
        deposits, excess, ratio = v
        if ratio <= 1:
            return "reserves", deposits*ratio+excess, "money", f"deposits {deposits}*{ratio}+excess {excess}"
    if re.fullmatch(r"the reserve ratio is (?:#|%)\. if a bank gets @ in deposits what is the maximum amount it can lend", q):
        ratio, deposits = v
        if ratio <= 1:
            return "lend", deposits*(1-ratio), "money", f"single bank: {deposits}*(1-{ratio})"
    if re.fullmatch(r"if @ is deposited into a checking account and excess reserves increase by @ the reserve ratio must be:?", q):
        amount, excess = v
        if excess <= amount:
            return "reserve_ratio", 1-excess/amount, "rate", f"1-excess {excess}/deposit {amount}"
    if re.fullmatch(r"if a bank has total reserves of @ and demand deposits of @, what is the amount by which demand "
                    r"deposits can expand in the banking system, assuming a % reserve ratio", q):
        total, deposits, ratio = v
        if ratio <= 1 and total >= deposits*ratio:
            return "deposit_expansion", total/ratio-deposits, "money", f"reserves {total}/({ratio})-deposits {deposits}"
    if re.fullmatch(r"the fed buys @ of government bonds from a bank\. what will be the effect of this purchase on the "
                    r"money supply, if the reserve ratio is %, if banks maintain no excess reserves, and if there is no change "
                    r"in the public's currency holdings", q):
        purchase, ratio = v
        if ratio <= 1:
            return "open_market", purchase/ratio, "money", f"deposit creation {purchase}/({ratio})"
    if re.fullmatch(r"if @ in currency is deposited in a bank, what is the potential change in the total money supply "
                    r"resulting from this transaction if the reserve ratio, r, is %", q):
        currency, ratio = v
        if ratio <= 1:
            return "net_creation", currency/ratio-currency, "money", f"full lending, deposits {currency}/({ratio})-cash {currency}"
    if re.fullmatch(r"the public wishes to hold % of its total money balances as cash, the remainder in the form of bank "
                    r"deposits, and banks hold cash reserves equal to % of the deposits\. what total amount of cash will be "
                    r"required, for use both by the banks and the public, for a total money supply of @", q):
        hold, reserve, total = v
        if hold <= 1 and reserve <= 1:
            return "cash", total*(hold+(1-hold)*reserve), "money", f"{total}*({hold}+(1-{hold})*{reserve})"


def _valuation(q, v):
    party = _PARTY
    if re.fullmatch(r"an investment will pay out @ (?:p\.a\.|annually|per year) forever\. "
                    r"what is that investment worth if the market discount rate is %", q) or re.fullmatch(
            r"if a preferred share of stock pays dividends of @ per year,? and the required rate of return "
            r"for the stock is %,? then what is its intrinsic value", q):
        cash, rate = v
        return "perpetuity", cash/rate, "money", f"year-end perpetuity {cash}/({rate})"
    if re.fullmatch(r"if a stock pays a @ dividend this year, and the dividend has been growing % annually, "
                    r"what will be the stock's intrinsic value, assuming a required rate of return of %", q):
        dividend, g, r = v
        if r > g:
            return "dividend", dividend*(1+g)/(r-g), "money", f"constant growth {dividend}*(1+{g})/({r}-{g})"
    if re.fullmatch(r"you are told an investment will generate income that grows at % p\.a\. forever when the market "
                    r"discount rate is %\. if the investment's next payout is @, what is the value of the investment", q):
        g, r, cash = v
        if r > g:
            return "growing_perpetuity", cash/(r-g), "money", f"next cash {cash}/({r}-{g})"
    if re.fullmatch(rf"{party} wants to have @ in (?:his|her|their) account after # years?\. "
                    rf"if interest is compounded annually at %, how much should {party} invest now", q):
        goal, n, r = v
        if n.denominator == 1 and 1 <= n <= 100:
            return "invest_now", goal/(1+r)**int(n), "money", f"PV={goal}/(1+{r})^{n}"
    if re.fullmatch(rf"{party} wants to invest @ into an account that compounds annually\. "
                    r"the interest rate at this bank is %\. how much money will be in the account after # years?", q):
        principal, r, n = v
        if n.denominator == 1 and 1 <= n <= 100:
            return "annual", principal*(1+r)**int(n), "money", f"FV={principal}*(1+{r})^{n}"
    if re.fullmatch(r"a bond yielding % interest pays annual interest of @\. what is the face value of the bond", q):
        r, interest = v
        return "par", interest/r, "money", f"annual coupon {interest}/coupon rate ({r})"
    if re.fullmatch(r"what is the effective yield of an? @ bond, maturing in # year, and purchased for @, if it earns "
                    r"a nominal annual interest rate of % *\?(?: give answer to nearest \(# / #\)% *\.)?", q):
        face, n, price, rate = v[:4]
        if n == 1:
            return "holding_return", face*(1+rate)/price-1, "rate", f"one-year holding period: {face}*(1+{rate})/{price}-1"
    if re.fullmatch(r"what is the price of an? #[- ]year bond \(face value @\) that pays no coupons,? if its yield is %", q):
        n, face, rate = v
        if n.denominator == 1 and 1 <= n <= 100:
            return "zero_coupon", face/(1+rate)**int(n), "money", f"annual yield: {face}/(1+{rate})^{n}"
    if re.fullmatch(r"what is the price of an? #[- ]year bond \(face value @\),? paying % (?:annual )?coupons,? "
                    r"with a yield of %", q):
        n, face, coupon, rate = v
    elif re.fullmatch(r"a security has a maturity value of @\; its coupon rate is % and its yield is required to be %\. "
                      r"what would a buyer pay for this security if the security is due # years? from now", q):
        face, coupon, rate, n = v
    elif re.fullmatch(r"when a security has a maturity value of @ and the coupon rate is %, what are you willing to pay "
                      r"for it when it is due next year and the yield is %", q):
        face, coupon, rate = v
        n = F(1)
    elif re.fullmatch(rf"{party} issues an? #[- ]year @ bond that pays @ every # months\. "
                      r"if the current market interest rate is %, what is the fair market value of the bond", q):
        years, face, cash, months, annual = v
        if not (months.denominator == years.denominator == 1 and months and 12 % months == 0):
            return None
        n, coupon, rate = years*12/months, cash/face, annual*months/12
    else:
        return None
    if n.denominator == 1 and 1 <= n <= 200:
        discount = 1/(1+rate)**int(n)
        factor = (1-discount)/rate if rate else n
        return "bond", face*(discount+coupon*factor), "money", (
            f"PV of par {face} and coupon {coupon*face}; periods={n}, period yield={rate}; annual unless frequency given")


def _pay(q, v):
    p = _PARTY
    if re.fullmatch(rf"{p} (?:receives?|is paid) (?:at |a |an )?% commission on all (?:his |her )?sales\. "
                    rf"(?:if {p} sales (?:for the [a-z]+ )?(?:are|were) @, how much commission does {p} earn|"
                    rf"if {p} sold @ worth of [a-z ]+, what was {p} commission|what would {p} income be for the "
                    rf"[a-z]+ in which {p} sold @ worth of [a-z ]+)", q) or re.fullmatch(
            rf"{p} works on a straight % commission basis\. {p} sales [a-z ]+ (?:were|are) @\. how much did {p} ?earn", q):
        rate, sales = v
        return "commission", sales*rate, "money", f"all sales {sales}*rate {rate}"
    if re.fullmatch(rf"{p} receives? (?:at |a |an )?% commission on all sales\. if {p} received a @ commission, "
                    rf"what were {p} sales", q):
        rate, pay = v
        return "commission_base", pay/rate, "money", f"commission {pay}/rate {rate}"
    if re.fullmatch(rf"{p} receives? (?:a |an )?% commission on all {p} sales\. {p} receives an additional % on all of "
                    rf"{p} sales above @\. how much will {p} earn if {p} sells @ worth of [a-z ]+", q):
        base, extra, threshold, sales = v
        return "tiered", sales*base+max(0, sales-threshold)*extra, "money", f"{sales}*{base}+max(0,{sales}-{threshold})*{extra}"
    if re.fullmatch(rf"{p} receive an? % commission on all sales above @, and a salary of @ per month\. "
                    rf"what would {p} income be if {p} total sales in # month were @", q):
        rate, threshold, salary, term, sales = v
        if term == 1:
            return "base_plus", salary+max(0,sales-threshold)*rate, "money", f"{salary}+max(0,{sales}-{threshold})*{rate}"
    if re.fullmatch(rf"{p} receives a weekly salary of @,? plus an? % commission on {p} sales over @\. "
                    rf"last week {p} sales were @\. what were {p} earnings for the week", q):
        salary, rate, threshold, sales = v
        return "base_plus", salary+max(0,sales-threshold)*rate, "money", f"{salary}+max(0,{sales}-{threshold})*{rate}"
    if re.fullmatch(rf"{p} earns a semi-monthly salary of @,? plus a commission of % of {p} monthly sales\. during "
                    rf"{p} sold @ worth of [a-z ]+\. what were {p} total earnings for the month", q):
        pay, rate, sales = v
        return "semimonthly", 2*pay+sales*rate, "money", f"2*{pay}+{sales}*{rate}"
    if re.fullmatch(rf"{p} sells [a-z ]+ for @ each\. {p} receives an? % commission on each [a-z ]+\. "
                    rf"last week {p} sold # [a-z ]+\. what were {p} total earnings", q):
        price, rate, count = v
        return "unit_sales", price*rate*count, "money", f"{count} units at {price}*{rate}"
    if re.fullmatch(rf"{p} (?:receives|is paid) (?:@|# cents) (?:commission )?(?:for each|on every) [a-z ]+\. "
                    rf"(?:if {p} sells # [a-z]+ what is {p} commission|last week, {p} sold # [a-z]+\. "
                    rf"what was the amount of {p} commission)", q):
        each, n = v
        if "# cents" in q:
            each /= 100
        return "piece", each*n, "money", f"{n} items * {each} dollars"
    if re.fullmatch(rf"{p}worked # hours last week\. {p} was paid time and a half for # hours and double time for "
                    rf"# hours\. {p} regular rate was @ per hour\. calculate {p} total earnings for the week", q):
        total, half, double, rate = v
        if total >= half+double:
            return "overtime", (total+half/2+double)*rate, "money", f"({total}+{half}/2+{double})*{rate}"
    if re.fullmatch(r"find the total earnings of an employee who worked # hours and earns @ per hour with time and "
                    r"a half for more than # hours per week", q):
        total, rate, threshold = v
    elif re.fullmatch(rf"{p} worked # hours last week\. {p} salary *:? provides for a base rate of @ per hour and "
                      rf"time and a half for overtime\. what were {p} gross earnings last week\? "
                      r"the standard work week is # hours", q):
        total, rate, threshold = v
    else:
        return None
    return "weekly", (total+max(0,total-threshold)/2)*rate, "money", f"({total}+max(0,{total}-{threshold})/2)*{rate}"


def _trade(q, v):
    p = _PARTY
    if re.fullmatch(rf"{p} sold [a-z ]+ for @ at a loss of % of (?:his|her|the|their) original cost\. "
                    rf"find the original cost of {p}", q):
        sale, loss = v
        if loss < 1:
            return "loss", sale/(1-loss), "money", f"sale {sale}/(1-loss {loss})"
    if re.fullmatch(rf"{p} was sold at a gain of % on its original cost\. find the percent the selling price is of the original cost", q):
        return "gain", 1+v[0], "rate", f"1+gain {v[0]}"
    if re.fullmatch(rf"{p} sells [a-z ]+ at % of the cost\. find {p} percent of gain", q):
        if v[0] >= 1:
            return "gain", v[0]-1, "rate", f"sale/cost {v[0]}-1"
    if re.fullmatch(rf"{p} (?:at |has )?a list price of @ with an? (?:trade )?discount of %\. "
                    rf"what is the net price of {p}", q):
        listed, rate = v
        if rate <= 1:
            return "net", listed*(1-rate), "money", f"list {listed}*(1-discount {rate})"
    if re.fullmatch(rf"{p} for @ with a trade discount of %\. what is {p} for each [a-z]+, i\.e\., what is the net price", q):
        listed, rate = v
        if rate <= 1:
            return "net", listed*(1-rate), "money", f"list {listed}*(1-discount {rate})"
    if re.fullmatch(rf"{p} has a list price of @\. {p} trade discount is @\. find the net price", q):
        listed, discount = v
        if listed >= discount:
            return "net", listed-discount, "money", f"list {listed}-discount {discount}"
    if re.fullmatch(rf"{p} has a list price of @ and the seller is offering an? @ trade discount\. "
                    r"what is the percentage of the discount", q):
        listed, discount = v
        if listed >= discount:
            return "trade_discount", discount/listed, "rate", f"trade discount {discount}/list {listed}"
    if re.fullmatch(rf"{p} is offering a discount of @ on {p}\. the discount rate is %\. what is the list price", q):
        discount, rate = v
        if rate <= 1:
            return "list", discount/rate, "money", f"discount {discount}/rate {rate}"
    if re.fullmatch(r"what is the net amount obtained from @ successively discounted at %(?:(?:, |,? and )%){1,5}", q) or re.fullmatch(
            rf"{p} list-priced at @\. what will {p} pay for each [a-z]+ if a chain discount of %(?:(?:, |,? and )%){{1,5}} is being offered", q):
        listed, *rates = v
        if max(rates) <= 1:
            return "chain", listed*prod(1-x for x in rates), "money", f"{listed}*"+"*".join(f"(1-{r})" for r in rates)
    if re.fullmatch(rf"{p} (?:bought|purchased) {p} (?:priced at |for )@, (?:with|less) an? % discount\. the state sales tax was % "
                    rf"and the city (?:sales )?tax (?:was|vas) %\. how much did {p} pay(?: for {p})?", q):
        price, rate, state, local = v
        if max(rate,state,local) <= 1:
            return "taxes", price*(1-rate)*(1+state+local), "money", f"both taxes on same net {price}*(1-{rate})*(1+{state}+{local})"
    if re.fullmatch(r"what was the amount of an invoice for which @ was payment in full after a cash discount of @ was taken", q):
        payment, discount = v
        return "invoice", payment+discount, "money", f"invoice=payment {payment}+discount {discount}"
    if re.fullmatch(rf"{p} (?:is|are) buying [a-z ]+ for @ each\. {p} wish(?:es)? to have a markup of % on the cost\. "
                    rf"find {p} selling price", q):
        cost, markup = v
        return "markup_cost", cost*(1+markup), "money", f"cost {cost}*(1+markup {markup})"
    if re.fullmatch(rf"{p} wishes to sell {p} that cost [a-z]+ @ at an? % markup based on the selling price\. "
                    rf"what is {p} selling price", q):
        cost, margin = v
    elif re.fullmatch(rf"{p} wishes to sell {p} with an? % margin on the selling price\. the cost of {p} is @\. "
                      rf"find {p} selling price", q):
        margin, cost = v
    else:
        return None
    if margin < 1:
        return "margin_price", cost/(1-margin), "money", f"cost {cost}/(1-margin {margin})"


def _fixed_assets(q, v):
    p = _PARTY
    if re.fullmatch(rf"{p} (?:owns|has) (?:a piece of )?property assessed at @ in [a-z ]+ which has a tax rate of @ per @\. "
                    rf"how much in property taxes does {p} pay", q):
        assessed, rate, basis = v
        return "assessment", assessed*rate/basis, "money", f"assessed {assessed}*{rate} per {basis}"
    if re.fullmatch(rf"what is the (?:property )?tax on {p} with an assessed ?value of @ if the tax rate (?:charged )?is %", q):
        assessed, rate = v
        return "property_tax", assessed*rate, "money", f"assessed {assessed}*{rate}"
    if re.fullmatch(r"the tax rate in the (?:town|city) of ([a-z ]+) is %\. if a tax of @ was paid on a piece of property "
                    r"and the assessment rate in \1 is %, what is the expected market value of the property", q):
        rate, tax, share = v
        return "market", tax/(share*rate), "money", f"tax {tax}/(assessment share {share}*rate {rate})"
    if re.fullmatch(rf"{p} has an annual budget of @\. its property has a total assessed valuation of @\. "
                    rf"what is {p} tax rate if other estimated receipts total @", q):
        budget, assessed, other = v
        if budget >= other:
            return "tax_rate", (budget-other)/assessed, "rate", f"(budget {budget}-other {other})/assessed {assessed}"
    if re.fullmatch(rf"{p} owns property with a market value of @\. the property is located in a city where assessed valuation "
                    rf"is % of actual value\. if the tax rate in the city is # mills per dollar, how much does {p} pay in real estate taxes", q):
        market, share, mill = v
        return "mills", market*share*mill/1000, "money", f"{market}*{share}*{mill} mills/1000"
    if re.fullmatch(rf"{p} owns a home worth @ in a town where homes are assessed at % of their market value\. "
                    rf"if {p} pays property taxes at the rate of @ per @, and % of {p} property taxes is spent on education, "
                    rf"how much of {p} taxes goes toward education", q):
        market, share, tax, basis, fraction = v
        if fraction <= 1:
            return "allocation", market*share*tax/basis*fraction, "money", f"{market}*{share}*({tax}/{basis})*{fraction}"
    if re.fullmatch(rf"{p} cost @\. it has an expected life of # hours after which it will have a scrap value of @\. "
                    r"what is the depreciation charge for a month in which it was used # hours", q):
        cost, life, salvage, use = v
        if cost >= salvage and life >= use:
            return "usage", (cost-salvage)*use/life, "money", f"({cost}-{salvage})*{use}/{life} hours"
    if re.fullmatch(rf"{p} (?:bought|purchased) {p} for @\. depreciation was charged at the rate of % of the declining "
                    r"balance\. find the book value at the end of # years?", q):
        cost, rate, n = v
        if n.denominator == 1 and n <= 100 and rate <= 1:
            return "declining", cost*(1-rate)**int(n), "money", f"{cost}*(1-{rate})^{n}"
    if re.fullmatch(rf"{p} purchases {p} for @, and depreciates it on a straight-line basis for # years\. "
                    rf"what is the book value of {p} after # years of service", q):
        cost, n, elapsed = v
        if elapsed <= n:
            return "carrying", cost*(1-elapsed/n), "money", f"zero residual assumed: {cost}*(1-{elapsed}/{n})"
    if re.fullmatch(rf"{p} that cost @ # years ago is now worth @\. what is the average yearly depreciation", q) or re.fullmatch(
            rf"{p} buys {p} for @ and expects to use it for # years, after which {p} will have a salvage value of @\. "
            r"what is the straight-line depreciation that can be taken for the first year of ownership", q) or re.fullmatch(
            rf"{p} bought {p} for @\. it is ?estimated that {p} will last # years,? and have a salvage ?value of @\. "
            r"what is the ?annual depreciation ?allowance by the straight-line method", q):
        cost, years, residual = v
        if residual <= cost:
            return "straight_line", (cost-residual)/years, "money", f"({cost}-{residual})/{years} years"
    if re.fullmatch(rf"{p} bought {p} for @\. the estimated salvage ?value at the end of the # years is @\. "
                    r"use the straight-line ?method to find the depreciation after the first # years", q):
        cost, years, residual, elapsed = v
        if residual <= cost and years >= elapsed:
            return "accumulated", (cost-residual)*elapsed/years, "money", f"({cost}-{residual})*{elapsed}/{years}"
    if m := re.fullmatch(rf"{p} purchased {p} for @\. it has an estimated salvage value of @ at the end of # years\. "
                         r"using the sum-of-the-years-digits method, find the depreciation for the ([a-z]+) year", q):
        cost, residual, n = v
        y = "first second third fourth fifth sixth seventh eighth ninth tenth".split().index(m[1])+1
        if residual <= cost and n.denominator == 1 and y <= n:
            return "syd", (cost-residual)*(n+1-y)*2/(n*(n+1)), "money", f"({cost}-{residual})*({n}+1-{y})/sum(1..{n})"


def _other(q,v):
    p = _PARTY
    if re.fullmatch(rf"{p} owns # shares of {p} paying a quarterly dividend of @ per share, with an extra year-end "
                    rf"dividend of @ per share\. what was {p} total income from the stock for the year", q):
        shares, quarter, extra = v
        return "year_dividend", shares*(4*quarter+extra), "money", f"{shares}*(4*{quarter}+{extra})"
    if re.fullmatch(r"the dividend return per annum on an investment was @\. given this was an annual return of %, "
                    r"how much was invested", q):
        income, rate = v
        return "invested", income/rate, "money", f"annual income {income}/yield ({rate})"
    if re.fullmatch(r"what is the value of the tax shield if the value of the firm is @, its value if unlevered would be @, "
                    r"and the present value of bankruptcy and agency costs is @", q):
        levered, unlevered, costs = v
        return "tax_shield", levered-unlevered+costs, "money", f"levered {levered}-unlevered {unlevered}+PV(costs) {costs}"
    if re.fullmatch(r"a company last paid a dividend of @\. if the expected return on its equity is estimated at % and "
                    rf"its shares are currently quoted on {p} at @, what should the dividend growth rate be to ensure "
                    r"that the price is consistent with the pricing of a growing perpetuity", q):
        prior, r, price = v
        if prior and price:
            return "implied_growth", (price*r-prior)/(price+prior), "rate", f"solve {price}=({prior}*(1+g))/({r}-g)"
    if re.fullmatch(r"find the total earnings of an employee who earns @ per hour with time and a half for more than # "
                    r"hours per day if (?:he|she|they) worked # hours? on [a-z]+(?:(?:, |,? and )# hours? on [a-z]+){0,6}", q):
        rate, threshold, *hours = v
        days = re.findall(r"on ([a-z]+)", q)
        week = "monday tuesday wednesday thursday friday saturday sunday".split()
        if len(set(days)) == len(hours) and all(day in week for day in days) and max(hours+[threshold]) <= 24:
            extra = sum(max(0,h-threshold) for h in hours)
            return "day_pay", rate*(sum(hours)+extra/2), "money", f"{sum(hours)} hours, {extra} over daily {threshold}, wage {rate}"
    if re.fullmatch(rf"{p}sells for @\. the dollar markup is @\. find the percent markup based on the selling price", q):
        price, markup = v
        if price >= markup:
            return "retail_margin", markup/price, "rate", f"markup {markup}/retail {price}"
    if re.fullmatch(rf"{p} (?:is offering {p} at|has) a list price of @ with an? % discount\. what is the net price of {p}", q):
        price, discount = v
        if discount <= 1:
            return "net", price*(1-discount), "money", f"list {price}*(1-discount {discount})"


def infer(question: str, choices: tuple[str, ...]) -> Result | None:
    if (not isinstance(question, str) or not 5 <= len(question) <= 512 or not isinstance(choices, tuple)
            or not 2 <= len(choices) <= 26 or any(not isinstance(c, str) or not 1 <= len(c) <= 80 for c in choices)
            or not re.search(r"\$|%|\b(?:percent|commission|gnp|gdp|mpc|monopolist|monopolizes)\b", question, re.I)):
        return None
    try:
        q, v = _tokens(question)
        if not 1 <= len(v) <= 14:
            return None
        equations = [x for f in (_account, _economy, _bank, _valuation, _pay, _trade, _fixed_assets, _other) if (x := f(q,v))]
        if len(equations) == 1:
            return _select(choices, equations[0])
    except (ValueError, ZeroDivisionError, OverflowError, IndexError):
        return None
    return None
