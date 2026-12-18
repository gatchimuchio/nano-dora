# SPDX-License-Identifier: Apache-2.0
"""Bounded arithmetic for inventory, trade, accounting and cash-flow exercises.

Proof generation consumes the given facts only. Scalar and multi-quantity
outputs use a unique exact match at the declared/displayed precision. No rate
tables or lookup of outcomes from other items are used.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import prod
import re

from mmlu_economics import _dates, _advance
from mmlu_interest import _pick

_N = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,4}(?:\.[0-9]{1,8})?|[0-9]{1,14}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})"
_MIX = r"(?:[0-9]{1,4} *)?\( *[0-9]{1,3} */ *[0-9]{1,3} *\)"
_MONEY = re.compile(rf"\$ *({_N})(?!\d|[.,]\d)")
_RATE = re.compile(rf"(?<![\d.+-])({_MIX}|{_N}) *(?:%|percent\b)")
_WORDS = ("zero one two three four five six seven eight nine ten eleven twelve").split()
_ORD = ("first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth").split()
_COUNT = r"(?:\d{1,3}|" + "|".join(_WORDS[1:]) + ")"
_CAP = rf"({_COUNT})"
_RESULT = tuple[int, str, str, str]


def _num(s):
    if s in _WORDS:
        return F(_WORDS.index(s))
    if "(" in s:
        whole, frac = s.split("(")
        part = F(frac.rstrip(")").replace(" ", ""))
        if not 0 < part < 1:
            raise ValueError
        return F(whole.strip() or 0) + part
    return F(s.replace(",", ""))


def _choose(c, rule, trace, val, unit=""):
    """Require one answer. A request with mixed outputs is handled by _vector."""
    if unit and unit != "%":
        if not all(s.endswith(" "+unit) for s in c):
            return None
        c = tuple(s.removesuffix(" "+unit) for s in c)
    if unit == "%":
        c = tuple(s.replace(" percent", "%") for s in c)
        if not all(s.endswith("%") for s in c):
            return None
    p = _pick(c, rule, trace, F(val), unit == "%")
    if p:
        return p[0], "commerce_"+rule, p[2], p[3]+(" "+unit if unit and unit != "%" else "")
    return None


def _vector(c, rule, trace, expected, pattern):
    parsed = [re.fullmatch(pattern, s) for s in c]
    if not all(parsed):
        return None
    digits = [max(len(m[k+1].partition(".")[2]) for m in parsed) for k in range(len(expected))]
    rounded = tuple(F(int(v*10**d+F(1,2)), 10**d) for v,d in zip(expected,digits))
    hits = [i for i,m in enumerate(parsed) if tuple(_num(x) for x in m.groups()) == rounded]
    if len(hits) == 1:
        return hits[0], "commerce_"+rule, f"{trace}, half-up places={digits}", ",".join(map(str, rounded))
    return None


def _depreciation(q,c,m,r):
    if len(m) == 1 and len(r) == 1 and "book value" in q and re.search("declining[ -]balance", q):
        n = re.search(rf"\b(?:in|after) *{_CAP} years?", q)
        if n and 0 < r[0] < 1 and int(_num(n[1])) <= 100 and "salvage" not in q and "double" not in q:
            years = int(_num(n[1]))
            return _choose(c, "declining", f"book={m[0]}*(1-{r[0]})^{years}", m[0]*(1-r[0])**years)
    if r or not re.search(r"sum[- ]of[- ]the[- ]+years'?[- ]+digits", q):
        return None
    years = re.search(rf"(?:after|last) *{_CAP} *years",q)
    if not years:
        return None
    life = int(_num(years[1]))
    if not 1 <= life <= 100:
        return None
    if len(m) == 1 and re.search("worthless|no residual value",q):
        cost, scrap = m[0], F(0)
    elif len(m) == 2 and re.search(r"(?:trade-in|salvage|residual) value of \$",q):
        cost, scrap = m
    else:
        return None
    if cost <= scrap:
        return None
    unit = (cost-scrap)/(life*(life+1)//2)
    trace = f"SYD: ({cost}-{scrap})/{life*(life+1)//2} * remaining years"
    k = re.search(rf"first {_CAP} years",q)
    if k:
        n = int(_num(k[1]))
        if not 1 <= n <= life:
            return None
        exp = tuple(unit*(life-i) for i in range(n))
        if "book value" in q:
            return _choose(c, "book_value", trace+f", {n} years", cost-sum(exp))
        if "depreciation" in q and 2 <= n <= 6:
            return _vector(c, "syd_schedule", trace+f", first {n}", exp, ", ".join([rf"\$({_N})"]*n))
    ordinal = re.search(r"\b("+"|".join(_ORD)+r") year\b",q)
    if ordinal and "depreciat" in q:
        t = _ORD.index(ordinal[1])+1
        if t > life:
            return None
        value = (life+1-t)*unit
        if "straight line" in q and "difference" in q:
            value = abs(value - (cost-scrap)/life)
            c = tuple("$0" if s == "zero" else s for s in c)
            trace += ", difference from straight line"
        elif "straight line" in q:
            return None
        return _choose(c, "syd", trace+f", year {t}", value)
    return None


def _accounts(q,c,m,r):
    if len(m) == 3 and len(r) == 1 and 0 <= r[0] <= 1:
        if ("margin on sales" in q and "final inventory" in q and
                re.search(r"inventory of \$.*purchases totaled \$.*sales (?:totaled|were) \$",q)):
            initial, bought, sold = m
            value = initial+bought-sold*(1-r[0])
            if value >= 0:
                return _choose(c, "inventory", f"opening+purchases-COGS={initial}+{bought}-{sold}*(1-{r[0]})", value)
        if ("consolidated" in q and "total liabilities" in q and "owns" in q and
                q.count("liabilities total") == 2 and r[0] > F(1,2)):
            parent = re.match(r"([a-z]+),? (?:inc|co)\. owns ",q)
            inter = re.search(r"note payable to ([a-z]+)\.",q)
            if parent and inter and parent[1] == inter[1] and m[2] <= m[1]:
                return _choose(c, "consolidate", f"control; remove intercompany payable {m[0]}+{m[1]}-{m[2]}",
                               m[0]+m[1]-m[2])
        if "coinsurance clause" in q and q.count("?") == 0 and "insurance company pay" in q:
            if r[0] == 0 or re.search("deductible|replacement|other insurance",q):
                return None
            if re.search(r"insured .*? for \$.*?value of \$",q):
                cover, worth, loss = m
            elif re.search(r"worth \$.*?\$[0-9,.]+ (?:fire )?insurance",q):
                worth, cover, loss = m
            else:
                return None
            adjusted = min(cover, loss, loss*cover/(worth*r[0]))
            return _choose(c, "coinsurance", f"min(policy={cover}, loss={loss}, {loss}*{cover}/({worth}*{r[0]}))",
                           adjusted)
    if len(m) == 3 and not r:
        if re.search(r"assets.*liabilities.*claim of \$",q) and "creditor" in q and "secured" not in q:
            a,b,d = m
            return _choose(c,"liquidation",f"equal unsecured rank; {d}*min(1,{a}/{b})",d*min(1,a/b))
    if len(m) == 2 and len(r) == 1:
        if re.search(r"house and land.*land is worth \$.*insure *the house", q):
            return _choose(c, "insurable", f"exclude land: ({m[0]}-{m[1]})*{r[0]}",(m[0]-m[1])*r[0])
    if len(m) == 1 and not r and "inventory and prepaid expenses" in q:
        pair = re.search(r"current ratio of (\d+)-to-(\d+) and a quick ratio of (\d+)-to-(\d+)",q)
        if pair and "current liabilities" in q:
            a,b,d,e = map(F,pair.groups())
            if a/b >= d/e:
                return _choose(c,"nonquick",f"current less quick = {m[0]}*({a}/{b}-{d}/{e})",m[0]*(a/b-d/e))
    if len(m) == 1 and not r and "par value" in q and "split" in q:
        split = re.search(r"split .*?stock (\d+) for (\d+)",q)
        if split and "after the split" in q and "par value" in q.split("after the split")[1]:
            a,b = map(F,split.groups())
            return _choose(c,"split",f"constant aggregate par; {m[0]}*{b}/{a}",m[0]*b/a)
    if len(m) == 4 and "premium" in q and "policy" in q and "on a loss of" in q and "per $" in q:
        cap, price, basis, loss = m
        return _vector(c,"premium_cap",f"premium={cap}*{price}/{basis}; payout=min({loss},{cap})",
                       (cap*price/basis, min(loss,cap)), rf"\$({_N}) and \$({_N})")
    if len(m) == 2 and not r and "property-damage" in q and "limit of" in q and "extent of" in q:
        if "deductible" not in q and "pay" in q:
            return _choose(c, "liability_cap",f"single loss and cap min{m}",min(m))
    return None


def _tax(q,c,m,r):
    if "tax" not in q:
        return None
    if len(m) == 2 and not r and "assessed valuation" in q and "tax rate" in q:
        if "needs $" in q and q.index("needs $") < q.index("assessed valuation"):
            return _choose(c,"levy",f"proceeds/assessment={m[0]}/{m[1]}",m[0]/m[1],"%")
    if len(r) == 1 and len(m) >= 3 and ("assessed" in q or "tax rate" in q) and "per $" in q:
        if re.search(r"market value of \$.*assessed.*tax rate is \$",q) and len(m)==3:
            total, fee, basis = m
        elif re.search(r"tax rate is \$.*market values.*assessed",q):
            fee, basis = m[:2]
            total = sum(m[2:])
        elif "assessed valuation" in q and "of the tax" in q and "collector" in q and len(m)==3:
            total, fee, basis = m
            return _choose(c,"collection",f"{total}*{fee}/{basis}*(1+{r[0]})",total*fee/basis*(1+r[0]))
        else:
            return None
        return _choose(c,"assessment",f"{total}*{r[0]}*{fee}/{basis}", total*r[0]*fee/basis)
    if len(m)==1 and len(r)==2:
        if "total taxable payroll" in q and "federal and state" in q and "sent to the federal" in q:
            return _vector(c,"payroll",f"apply each {r} to {m[0]}", (m[0]*r[0],m[0]*r[1]),
                           rf"\$({_N}) and \$({_N})")
        if "collection fee" in q and "assessed valuation" in q and "of the tax" in q:
            return _choose(c,"tax_base",f"{m[0]}/({r[0]}*(1+{r[1]}))",m[0]/(r[0]*(1+r[1])))
    return None


def _investment(q,c,m,r):
    if "weighted-average cost of capital" in q and len(r)==5:
        if re.search(r"common equity and debt.*cost of common equity.*pretax cost of debt.*tax rate",q):
            w,v,e,d,t = r
            if w+v == 1 and 0<=t<=1:
                return _choose(c,"wacc",f"weights {w}+{v}=1; equity {e}, debt {d}*(1-{t})",
                               w*e+v*d*(1-t),"%")
    if not m and "equal weighted portfolio" in q and "expected return" in q:
        securities = re.match(r"securities ([a-z, ]+) have an? expected return", q)
        selected = re.search(r"composed of securities ([a-z, ]+)$",q)
        if securities and selected:
            ids = re.findall(r"\b[a-z]\b",securities[1])
            target = re.findall(r"\b[a-z]\b",selected[1])
            if len(ids)==len(r)==len(set(ids)) and target and len(target)==len(set(target)) and set(target)<=set(ids):
                values = [r[ids.index(k)] for k in target]
                return _choose(c,"equal_weight",f"mean of matched returns {values}",sum(values)/len(values),"%")
    if "abnormal return" in q and len(r)==2 and len(m)==2:
        b = re.search(r"beta (?:of the portfolio)?: *([\d.]+)",q)
        if b and re.search(r"rf:.*rm:.*beginning value.*ending value",q) and "dividend" not in q:
            alpha = (m[1]-m[0])/m[0]-r[0]-F(b[1])*(r[1]-r[0])
            return _choose(c,"alpha",f"return={m[1]}/{m[0]}-1; CAPM={r[0]}+{b[1]}*({r[1]}-{r[0]})",alpha)
    if (target := re.search(r"sortino ratio for fund ([a-z])$",q)) and "risk-free rate" in q:
        funds = re.findall(r"fund ([a-z]) has an annualized return of ([\d.]+)% and a downside deviation of ([\d.]+)%", q)
        matches = [(F(x)/100, F(y)/100) for k,x,y in funds if k==target[1]]
        if len(matches)==1 and len(r)==2*len(funds)+1 and "risk-free rate" in q.split("%")[-2]:
            a,b=matches[0]
            return _choose(c,"sortino",f"MAR=risk-free; ({a}-{r[-1]})/{b}",(a-r[-1])/b)
    if len(m)>=2 and "received dividends" in q and "total investment" in q and "rate of return" in q and not r:
        return _choose(c,"dividends",f"annual cash yield {sum(m[:-1])}/{m[-1]}",sum(m[:-1])/m[-1],"%")
    if len(m)==2 and len(r)==1 and "purchased for" in q and "maturing in one year" in q and "yield" in q:
        face, cost = m
        return _choose(c,"redemption",f"one-year yield={face}*(1+{r[0]})/{cost}-1",face*(1+r[0])/cost-1,"%")
    if len(m)==1 and len(r)==1 and "preferred stock" in q and "par value" in q and "rate of return" in q:
        if price := re.search(rf"selling for ({_MIX}|{_N})$",q):
            p = _num(price[1])
            return _choose(c,"preferred",f"dividend yield={m[0]}*{r[0]}/{p}", m[0]*r[0]/p,"%")
    if "spot rate" in q and "forward rate" in q and "one-year forward" in q and len(r)==2:
        if "1-year spot rate" in q and "2-year spot rate" in q and q.index("1-year spot")<q.index("2-year spot"):
            return _choose(c,"forward",f"annual compounding (1+{r[1]})^2/(1+{r[0]})-1",(1+r[1])**2/(1+r[0])-1)
    if "spot rate" in q and "annual coupon" in q:
        curve = re.findall(r"(\d+)-year spot rate is ([\d.]+)%",q)
        issue = re.search(r"([\d.]+)-par value (\d+)-year bond paying ([\d.]+)% annual coupon",q)
        if issue and len(r)==len(curve)+1 and 0<int(issue[2])==len(curve):
            if [int(t) for t,_ in curve] == list(range(1,len(curve)+1)):
                par = F(issue[1])
                factors=[(1+s)**-k for k,s in enumerate(r[:-1],1)]
                return _choose(c,"spot_curve",f"discount each coupon {r[-1]*par} and principal {par} on {r[:-1]}",
                               par*(r[-1]*sum(factors)+factors[-1]))
    if len(m)==2 and len(r)==1 and "net present value" in q and "end of each year" in q:
        t=re.search(rf"for {_CAP} years",q)
        if t and "initial investment" in q and "cash inflows" in q and q.index("initial investment")>q.index("cash inflows"):
            n=int(_num(t[1]))
            if 0<n<=100:
                return _choose(c,"npv",f"annual ordinary {m[0]}, {n} payments, r={r[0]}, initial {m[1]}",
                               sum(m[0]/(1+r[0])**k for k in range(1,n+1))-m[1])
    if len(m)==2 and len(r)==1 and "npv" in q and "costing" in q and "profits" in q:
        when = re.search(rf"in year {_CAP} and year {_CAP}\.",q)
        if when:
            years = tuple(int(_num(k)) for k in when.groups())
            if min(years)>0 and max(years)<=100 and len(set(years))==len(years):
                return _choose(c,"timed_npv",f"treat profits as flows of {m[1]}, years {years}, r={r[0]}, cost {m[0]}",
                               sum(m[1]/(1+r[0])**k for k in years)-m[0])
    return None


def _trade(q,c,m,r):
    if len(m)==1 and re.search(r"\bterms\b",q) and "paid" in q or (len(m)==1 and "amount due" in q):
        terms = re.search(r"(\d{1,2})/(\d{1,2})\)? *, *\(?n/(\d{1,3})",q)
        dates = _dates(q)
        if terms and dates and len(r) <= 1:
            pct, threshold, net = map(int,terms.groups())
            if pct<=0 or not 0<threshold<=net:
                return None
            if len(dates)==2 and "r.o.g" not in q:
                elapsed = (dates[1]-dates[0]).days
            elif len(dates)==3 and "r.o.g" in q and "delivered" in q:
                elapsed = (dates[2]-dates[1]).days
            else:
                return None
            if elapsed<0 or elapsed>net or (r and "trade discount" not in q):
                return None
            amount = m[0]*(1-r[0]) if r else m[0]
            discount = F(pct,100) if elapsed<=threshold else F(0)
            return _choose(c,"invoice",f"trade net {amount}; day {elapsed} vs {threshold}; discount {discount}",
                           amount*(1-discount))
    if len(m)==1 and "invoic" in q and "eom" in q and len(r)>=2 and "remitted" in q:
        term = re.search(r"(\d+)-eom",q)
        dates = _dates(q)
        if term and len(dates)==2 and dates[0].day<25 and "less " in q:
            if dates[1].month == dates[0].month % 12 + 1:
                rates = r if dates[1].day<=int(term[1]) else r[:-1]
                return _choose(c,"eom",f"trade then eligible EOM discounts {rates} on {m[0]}",m[0]*prod(1-x for x in rates))
    if len(m)==1 and r and "list price and the net price" in q and "discount" in q:
        if "discount of $" in q or "discount offered was $" in q:
            factor = prod(1-d for d in r)
            gross = m[0]/(1-factor)
            return _vector(c,"list_net",f"list={m[0]}/(1-{factor}); net=list*{factor}",
                           (gross,gross*factor),rf"list price: \$({_N}), net price: \$({_N})")
    if len(m)==1 and "discount" in q and "amount paid" in q:
        qty = re.search(rf"bought ({_N}) [a-z ]+ at \$",q)
        chain = re.search(r"\b(\d{1,2}(?:-\d{1,2})+)% discount",q)
        if qty and chain and "cash discount was taken" in q and len(r)==1:
            factors = [1-F(x)/100 for x in chain[1].split("-")]
            return _choose(c,"wholesale",f"{qty[1]}*{m[0]}*product{factors}*(1-{r[0]})",
                           _num(qty[1])*m[0]*prod(factors)*(1-r[0]))
    if len(m)==1 and "retail price" in q and "buying" in q and not r:
        chain = re.search(r"\b(\d{1,2}(?:-\d{1,2})+)% off the retail price",q)
        if chain and q.endswith("what is the retail price"):
            net = prod(1-F(x)/100 for x in chain[1].split("-"))
            return _choose(c,"gross_up",f"retail={m[0]}/{net}",m[0]/net)
    return None


def _cashflows(q,c,m,r):
    if len(m)==1 and len(r)==1 and "compounded" in q and "account" in q:
        years = re.search(rf"\b{_CAP} years",q)
        freq = re.search(r"compounded (annually|semiannually|quarterly|monthly)",q)
        if years and freq and "fee" not in q and q.count("compounded")==1:
            k={"annually":1, "semiannually":2, "quarterly":4, "monthly":12}[freq[1]]
            n = int(_num(years[1]))*k
            if not 1<=n<=600:
                return None
            exp = (1+r[0]/k)**n
            if "invest now" in q and "after" in q:
                return _choose(c,"investment",f"PV={m[0]}/(1+{r[0]}/{k})^{n}",m[0]/exp)
            if "how much will accumulate" in q and "deposit" in q and "each" not in q:
                return _choose(c,"accumulation",f"FV={m[0]}*(1+{r[0]}/{k})^{n}",m[0]*exp)
    if len(m)==1 and len(r)==1 and "monthly payment" in q and ("mortgage" in q or "pay off the loan" in q):
        years = re.search(rf"(?:in|for a|for) {_CAP}[ -]years?",q)
        if years and not re.search(r"down payment|fees|penalty|balloon|compounded|interest.only", q):
            n = int(_num(years[1]))*12
            if 0 < n <= 600:
                i = r[0]/12
                due = m[0]*i/(1-(1+i)**-n) if i else m[0]/n
                return _choose(c,"amortization",f"level end-month payment on {m[0]}, {n} months, i={i}",due)
    if len(m)==1 and len(r)==1 and "annually" in q and "to yield" in q and "deposit" in q:
        term = re.search(rf"(?:over|for) {_CAP} years",q)
        if term and not re.search("start|beginning", q):
            n = int(_num(term[1]))
            if 1<=n<=100:
                factor=sum((1+r[0])**k for k in range(n))
                return _choose(c,"sinking_fund",f"end-year contributions to {m[0]}, n={n}, r={r[0]}",m[0]/factor)
    if len(m)==1 and len(r)==1 and "interest" in q and "exact" in q:
        dates = _dates(q)
        days = re.search(r"\b(\d+)[ -]days?\b",q)
        if re.search(r"compound|discount|installment|monthly|penalty",q):
            return None
        if days and len(dates)<=1:
            n=int(days[1])
        elif not days and len(dates)==2:
            n=(dates[1]-dates[0]).days
        else:
            return None
        if not 0<n<=365:
            return None
        if "difference" in q and "bankers" in q:
            return _choose(c,"day_difference",f"{m[0]}*{r[0]}*{n}*(1/360-1/365)",
                           m[0]*r[0]*n*(F(1,360)-F(1,365)))
        if "exact interest" in q and "loan" in q:
            return _choose(c,"actual_days",f"exact simple interest {m[0]}*{r[0]}*{n}/365",m[0]*r[0]*n/365)
    if len(m)==1 and len(r)==1 and "interest = principal" in q and "on deposit" in q:
        months = re.search(r"for (\d+) months",q)
        if months and "annual" in q:
            return _choose(c, "simple_principal",f"P={m[0]}/({r[0]}*{months[1]}/12)",m[0]*12/r[0]/int(months[1]))
    if len(m)==2 and not r and "discount rate" in q and not re.search("fee|interest|penalty",q):
        days = re.search(r"(\d+) days before it was due",q)
        if days and "bank paid" in q:
            a,b=m
            d=(1-b/a)*360/int(days[1])
            if 0<d<1:
                hits = [i for i,x in enumerate(c) if (z:=_RATE.fullmatch(x)) and _num(z[1])/100==d]
                if len(hits)==1:
                    return hits[0],"commerce_discount_rate",f"bank (1-{b}/{a})*360/{days[1]}",str(d)
    if len(m)==2 and not r and "amount he borrowed" in q and "interest is" in q and "will pay" in q:
        return _choose(c,"principal",f"repayment less charge = {m[0]}-{m[1]}",m[0]-m[1])
    if len(m)==2 and len(r)==2 and "prepayment penalty" in q and "owes" in q and "total amount" in q:
        if "remaining" in q and "original" not in q:
            return _choose(c,"penalty",f"remaining principal plus penalty {m[1]}*(1+{r[1]})",m[1]*(1+r[1]))
    if len(m)==3 and not r and "carrying charge" in q and "down payment" in q:
        n = re.search(rf"{_CAP} monthly payments of",q)
        if n:
            return _choose(c,"carrying",f"{m[1]}+{n[1]}*{m[2]}-{m[0]}",m[1]+_num(n[1])*m[2]-m[0])
    if len(m)==3 and not r and "constant ratio formula" in q and "interest rate" in q:
        n = re.search(rf"{_CAP} equal monthly payments of",q)
        if n and "down payment" in q:
            principal = m[0]-m[1]
            count = _num(n[1])
            expense = count*m[2]-principal
            return _choose(c,"constant_ratio",f"24*{expense}/({principal}*({count}+1))",24*expense/principal/(count+1),"%")
    return None


def _retail(q,c,m,r):
    if len(m)==1 and len(r)==1:
        p, frac = m[0],r[0]
        if "tip" in q and re.search("final cost|how much money .* spend|total cost",q) and "tax" not in q:
            return _choose(c,"gratuity",f"{p}*(1+{frac})",p*(1+frac))
        if re.search("marked down|reduced the price|discount on",q) and re.search(
                "new price|selling for now|cost with the discount",q) and "tax" not in q.replace("not including tax",""):
            return _choose(c,"sale",f"{p}*(1-{frac})",p*(1-frac))
        if "selling price" in q and "of the total cost" in q and "cost of" in q:
            return _choose(c,"cost_ratio",f"{p}*{frac}",p*frac)
        if re.search("percent more than|% more than",q) and "increase over the cost" in q:
            return _choose(c,"increment",f"increase={p}*{frac}",p*frac)
        if "monthly charge" in q and "more than" in q and q.endswith("previous year"):
            return _choose(c,"prior",f"prior charge={p}/(1+{frac})",p/(1+frac))
        if "net income" in q and "spent on" in q and "week" in q and q.count("net income")==2:
            return _choose(c,"budget",f"weekly total={p}/{frac}",p/frac)
        if "sales tax" in q and "pairs" in q:
            qty = re.findall(rf"for {_CAP} pairs",q)
            if len(qty)==2:
                a,b = map(_num,qty)
                return _choose(c,"quantity_tax",f"{p}*{b}/{a}*(1+{frac})",p*b/a*(1+frac))
    if len(m)==1 and len(r)>1:
        if "list price" in q and q.count("marked it down")==len(r) and "pay" in q:
            return _choose(c,"markdowns",f"{m[0]} sequential reductions {r}",m[0]*prod(1-x for x in r))
        if "starting salary" in q and q.count("salary increases by")==len(r) and "salary be" in q:
            return _choose(c,"salary",f"{m[0]} sequential raises {r}",m[0]*prod(1+x for x in r))
    if len(m)==2 and len(r)==1 and "commission" in q and "salary" in q and "earnings" in q:
        period = re.search(rf"over a {_CAP} week period",q)
        if period and "a week" in q and "sales of" in q:
            weeks = _num(period[1])
            return _choose(c,"commission",f"{weeks}*{m[0]} + {m[1]}*{r[0]}",weeks*m[0]+m[1]*r[0])
    if len(m)==2 and not r:
        if "weekly sales" in q and "weekly earnings" in q and "selling cost percentage" in q:
            return _choose(c,"selling_cost",f"earnings/sales={m[1]}/{m[0]}",m[1]/m[0],"%")
        if "based on the cost and also based on the selling price" in q and "sells for" in q:
            margin = m[0]-m[1]
            return _vector(c,"markup",f"markup={margin}, bases {m[1]} and {m[0]}",
                           (100*margin/m[1],100*margin/m[0]),rf"({_N})%, ({_N})%")
        if "annual rent" in q and "per month" in q and "percent of increase" in q:
            return _choose(c,"rent",f"annualized={m[1]}*12/{m[0]}-1",m[1]*12/m[0]-1,"%")
        if "a kilogram" in q and "how many kilos" in q:
            return _choose(c,"weight",f"{m[0]}/{m[1]}",m[0]/m[1],"kilos")
    if not m and not r and "percent of increase" in q:
        old = re.search(rf"population .*? is approximately ({_N})\..*population was approximately ({_N})",q)
        sold = re.search(rf"sold ({_N}) [a-z ]+ one week and ({_N}) [a-z ]+ the next week",q)
        if old or sold:
            a,b = map(_num,old.groups()[::-1] if old else sold.groups())
            return _choose(c,"growth",f"({b}-{a})/{a}",(b-a)/a,"%")
    return None


def _units(q,c,m,r):
    if len(m)==1 and not r:
        p=m[0]
        if ("unit cost" in q or "unit rate" in q) and "each" not in q.split("$")[0]:
            count=re.search(r"(?:bag of|paid \$[\d,.]+ for) (\d+) ",q)
            if count:
                return _choose(c,"unit_price",f"{p}/{count[1]}",p/int(count[1]))
        if "at this rate" in q and "cost" in q:
            quantities = re.findall(r"bucket of (\d+) ([a-z ]+?)(?:\.| cost)",q)
            if len(quantities)==2 and quantities[0][1]==quantities[1][1]:
                x,y = [int(k[0]) for k in quantities]
                return _choose(c,"scale",f"{p}*{y}/{x}",p*y/x)
        if "sold" in q and "total cost" in q and "including tax" in q and "each" in q:
            count=re.search(r"sold (\d+) ([a-z]+)s\. each \2 cost",q)
            if count:
                return _choose(c,"units",f"{p}*{count[1]}",p*int(count[1]))
        if "average fixed cost" in q and "output" in q:
            periods=re.search(rf"output of ({_N}) .*?production to ({_N})",q)
            if periods and "production" in q and q.count("average fixed cost")==2:
                a,b=map(_num,periods.groups())
                return _choose(c,"fixed_per",f"FC fixed, {p}*{a}/{b}",p*a/b)
        if "per hour" in q and "cost of his labor" in q and "overtime" not in q:
            hours=re.search(rf"spent ({_MIX}|{_N}) hours",q)
            if hours:
                n=_num(hours[1])
                return _choose(c,"hourly",f"{p}*{n}",p*n)
        if "hourly rate" in q and "total of" in q:
            hours=re.search(rf"total of ({_N}) hours",q)
            if hours and q.count("hourly rate")>1:
                n=_num(hours[1])
                return _choose(c,"hourly_rate",f"{p}/{n}",p/n)
        if "cost per" in q and "expenses" in q and "produced" in q:
            number = re.search(rf"produced ({_N}) ([a-z]+)s\.",q)
            if number and ("cost per "+number[2]) in q:
                return _choose(c,"unit_cost",f"{p}/{_num(number[1])}",p/_num(number[1]))
        if "partners" in q and "share profits and losses equally" in q and "each partner" in q:
            if re.match(r"[a-z]+ and [a-z]+ are partners",q):
                return _choose(c,"partners",f"{p}/2",p/2,"each")
        if "propensity to save" in q and "disposable income" in q:
            expense=re.search(rf"expenditures were ({_N})",q)
            if expense and "marginal" not in q:
                return _choose(c,"aps",f"(income-expense)/income=({p}-{expense[1]})/{p}",1-_num(expense[1])/p,"%")
        if "per pound" in q and "charge to ship" in q:
            weight=re.search(r"(\d+)-pound",q)
            if weight:
                return _choose(c,"freight",f"{p}*{weight[1]}",p*int(weight[1]))
        if "/lb" in q and "bag cost" in q:
            weight=re.search(r"(\d+)-lb bag",q)
            if weight:
                return _choose(c,"weight_cost",f"{p}*{weight[1]}",p*int(weight[1]))
    if len(m)==2 and not r and "breakeven" in q and "fixed" in q and "sell for" in q:
        x = re.search(rf"([a-z]+) sell for .*?cost .*?({_N}) *(?:\\textcent|cents)",q)
        if x:
            variable = _num(x[2])/100
            if variable<m[1]:
                volume = m[0]/(m[1]-variable)
                if volume.denominator==1:
                    return _choose(c,"breakeven",f"fixed/contribution={m[0]}/({m[1]}-{variable})",volume,x[1])
    if len(r)==1 and not m and "more units" in q and "how many units" in q:
        x=re.search(r"makes (\d+) units",q)
        if x and (units := int(x[1])*(1+r[0])).denominator==1:
            return _choose(c,"productivity",f"{x[1]}*(1+{r[0]})",units,"units")
    return None


def infer(question: str, choices: tuple[str,...]) -> _RESULT | None:
    if (not isinstance(question,str) or not 1<=len(question)<=480 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or not all(isinstance(s,str) and 1<=len(s)<=160 for s in choices)):
        return None
    q=" ".join(question.lower().replace("’","'").split()).rstrip(" ?.").replace("instal-lment","installment")
    if not re.search(r"\d",q) or re.search(r"[-−] *\$|\$ *[-−]",q):
        return None
    guard=q.replace("not including tax","").replace("did not sell","").replace("does not withdraw","")
    if re.search(r"\b(?:not|exclude|never|unless|instead of paying|exclude|approximate fee|except|without)\b", guard):
        return None
    c=tuple(" ".join(s.strip().lower().replace("−","-").split()).rstrip(". ") for s in choices)
    try:
        q=re.sub(r"\?? *give (?:the )?answer to (?:the )?nearest \( *1 */ *10 *\)%$", "",q).rstrip(". ?")
        q=re.sub(r" *\(nearest 10th of 1%\)", "", q)
        q=re.sub(r"(\d)% *percentof",r"\1% of",q)
        m=[_num(x) for x in _MONEY.findall(q)]
        if len(m)!=q.count("$") or any(x<=0 for x in m):
            return None
        r=[_num(x)/100 for x in _RATE.findall(q)]
        if any(x<0 for x in r):
            return None
        for solve in (_depreciation,_accounts,_tax,_investment,_trade,_cashflows,_retail,_units):
            out=solve(q,c,m,r)
            if out is not None:
                return out
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return None
