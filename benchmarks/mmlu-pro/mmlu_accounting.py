# SPDX-License-Identifier: Apache-2.0
"""Classroom cost and ledger exercises. No external rates or reporting rules.

Use exact fractions up to the final displayed precision. A monetary column
can repeat the currency sign on each amount or omit it. A parsed alternative
must reconcile every requested component, irrespective of answer ordering.
"""
from __future__ import annotations

from calendar import monthrange
from fractions import Fraction as F
import math
import re

from mmlu_commerce import _COUNT, _N, _ORD, _num


_MONTHS = "january february march april may june july august september october november december".split()
_M = "(?:" + "|".join(_MONTHS + [s[:3] for s in _MONTHS]) + ")"
_AMT = rf"\$({_N})(?!\d|[.,]\d)"
_CASH = rf"\$?({_N})"


def _clean(s):
    text = s.lower().replace("’", "'").replace("‚äì", "-").replace("–", "-")
    text = re.sub(r"\$\s+", "$", text.replace("\\$", "$"))
    text = re.sub(r"(?<=\d)\s*percent\b", "%", text)
    return " ".join(text.split()).rstrip(" .?")


def _month(s):
    month, = [i for i, name in enumerate(_MONTHS, 1) if s in (name, name[:3])]
    return month


def _one(q, pattern):
    match, = re.finditer(pattern, q)
    return match


def _finish(hits, rule, trace, value):
    if len(hits) == 1:
        return hits[0], "accounting_" + rule, trace, str(value)


def _vector(c, rule, trace, values, pattern):
    parsed = [re.fullmatch(pattern, s) for s in c]
    if not all(parsed) or any(x < 0 for x in values):
        return
    places = [max(len(m[i+1].partition(".")[2]) for m in parsed) for i in range(len(values))]
    rounded = tuple(F(int(x*10**p+F(1, 2)), 10**p) for x, p in zip(values, places))
    hits = [i for i, m in enumerate(parsed) if tuple(map(_num, m.groups())) == rounded]
    return _finish(hits, rule, f"{trace}; half-up places={places}", ", ".join(map(str, rounded)))


def _cash(c, rule, trace, value):
    return _vector(c, rule, trace, (value,), _CASH)


def _units(c, rule, trace, value):
    if value >= 0 and value == int(value):
        return _vector(c, rule, trace, (value,), rf"({_N})")


def _take(layers, qty, newest):
    """Withdraw a quantity from one end of a chronological list of lots."""
    value = 0
    for count, price in (reversed(layers) if newest else layers):
        used = min(count, qty)
        value += used*price
        qty -= used
    if qty:
        raise ValueError
    return value


def _stock(q, c, amounts):
    if "inventory" not in q or "perpetual" in q:
        return
    if "quantity cost per" in q and "on hand" in q:
        # Dated opening lot followed by purchases. Allow one calendar
        # rollover, e.g. an opening in December and receipts in January.
        h = _one(q, r"quantity cost per ([a-z]+) ")
        scale = 1000 if h[1] == "m" else 1
        held = _one(q, rf"(?:has *|there are )({_N}) (?:of these )?[a-z -]+ on hand|on hand is ({_N})")
        qty = _num(held[1] or held[2])
        data = q[h.end():]
        lot = re.compile(rf"(?:(inventory|purchase)(?:,| of)? )?({_M})\.? (\d{{1,2}})\.? "
                         rf"(?:(\(beginning inventory\)|purchase) )?({_N}) {_AMT} ")
        layers, dates = [], []
        while m := lot.match(data):
            if bool(m[1]) == bool(m[4]):
                return
            record = m[1] or m[4]
            if ("inventory" in record) != (not layers):
                return
            month, day = _month(m[2]), int(m[3])
            if not 1 <= day <= monthrange(2000, month)[1]:
                return
            dates.append((month, day))
            layers.append((_num(m[5]), _num(m[6])/scale))
            data = data[m.end():]
        if (len(layers) < 2 or len(layers) != len(amounts) or qty < 0 or qty != int(qty)
                or any(t <= 0 or t != int(t) for t, _ in layers) or len(set(dates)) != len(dates)):
            return
        offsets = [((m-dates[0][0]) % 12, d) for m, d in dates]
        if offsets != sorted(offsets) or "inventory" not in data or "value" not in data:
            return
        total = sum(t for t, _ in layers)
        if qty > total:
            return
        cost = sum(t*p for t, p in layers)
        # Closing inventory has the *opposite* age ordering to COGS.
        methods = re.findall(r"\b(?:fifo|lifo|average cost)\b", data)
        results = {"fifo": _take(layers, qty, True), "lifo": _take(layers, qty, False),
                   "average cost": cost*qty/total}
        trace = f"ending={qty}; available={total} at cost {cost}; chronological (units,unit cost)={layers}"
        if len(methods) == 1:
            return _cash(c, "ending_stock", trace+", "+methods[0], results[methods[0]])
        if len(set(methods)) == len(methods) == 3:
            fmt = ", ".join(rf"(?:{name}: )?{_CASH}" for name in methods)
            return _vector(c, "inventory_methods", trace+", "+str(methods), [results[k] for k in methods], fmt)
    if "periodic inventory" in q and "cost of goods sold" in q:
        method = _one(q, r"\b(fifo|lifo|weighted average)\b")[1]
        if method == "weighted average":
            start = _one(q, rf"inventory at ({_M}) 1 consisted of ({_N}) units at a total cost of {_AMT}")
            sold = _one(q, rf"sold ({_N}) units on ({_M}) (\d+) for {_AMT}")
            data = q.partition("unit cost total cost ")[2]
            if not data or start[1] != sold[2] or not q.endswith("for "+start[1]):
                return
            total, cost, day = _num(start[2]), _num(start[3]), 1
            qty = _num(sold[1])
            if not 1 <= int(sold[3]) <= monthrange(2000, _month(start[1]))[1]:
                return
            available = total
            for _ in range((len(amounts)-2)//2):
                row = re.match(rf"{start[1]} (\d+) ({_N}) {_AMT} {_AMT} ", data)
                if not row or not day < int(row[1]) <= monthrange(2000, _month(start[1]))[1]:
                    return
                day = int(row[1])
                n, unit, subtotal = map(_num, row.group(2, 3, 4))
                if n*unit != subtotal or n != int(n) or n <= 0:
                    return
                total += n
                cost += subtotal
                if day <= int(sold[3]):
                    available += n
                data = data[row.end():]
            if (qty == int(qty) and qty <= available and len(amounts) >= 4 and len(amounts)%2 == 0
                    and re.match(r"[a-z ]*sold ", data) and "return" not in data):
                return _cash(c, "weighted_cogs", f"periodic pool {cost}/{total} times {qty} sold", cost*qty/total)
        else:
            data = q.partition("inventory transactions for the month of ")[2]
            month, _, data = data.partition(": ")
            layers, day = [], 0
            while m := re.match(rf"(\d+)/(\d+) (purchase|beginning inventory) ({_N}) units at {_AMT} ", data):
                if ((m[3] == "purchase") != bool(layers) or _month(month) != int(m[1])
                        or not day < int(m[2]) <= monthrange(2000, int(m[1]))[1]):
                    return
                day = int(m[2])
                layers.append((_num(m[4]), _num(m[5])))
                data = data[m.end():]
            sale = re.match(rf"(\d+)/(\d+) sales at {_AMT} per unit ({_N}) units ", data)
            if (sale and layers and len(layers)+1 == len(amounts) and _month(month) == int(sale[1])
                    and day <= int(sale[2]) <= monthrange(2000, int(sale[1]))[1]
                    and "inventory" in data and q.endswith("month of "+month)):
                qty = _num(sale[4])
                if qty!=int(qty) or any(t!=int(t) or not t for t,p in layers):
                    return
                cost = _take(layers, qty, method == "lifo")
                return _cash(c, "layers", f"{method} COGS; sold={qty}, oldest first lots={layers}", cost)
    if "inventory turnover" in q:
        if not amounts and not re.search(r"retail|selling price|units|days|sales",q) and re.search(r"procedure|compute|calculate", q) and "turnover rate" in q:
            patt = (r"(?:(?:the )?inventory turnover rate (?:can be|is) (?:calculated|found|determined) by )?"
                    r"(?:divide|dividing) (?:the )?cost of goods sold by (?:the )?average inventory")
            return _finish([i for i, s in enumerate(c) if re.fullmatch(patt, s)],
                           "cost_turnover", "at cost: annual flow divided by average stock", "COGS/mean inventory")
        if len(amounts) == 1 and re.search(r"cogs remains? the same", q):
            old = _num(_one(q, rf"inventory turnover(?: \(it\))? is ({_N}) times")[1])
            new = _num(_one(q, rf"(?:improved|changed|reduced) to ({_N}) times")[1])
            delta = amounts[0]/old - amounts[0]/new
            if not delta or not re.search(r"cost of goods sold \(cogs\) of \$", q):
                return
            hits = []
            for i, s in enumerate(c):
                m = re.fullmatch(rf"{_CASH} is (released|additionally invested)", s)
                if m and _num(m[1]) == abs(delta) and (m[2]=="released") == (delta>0):
                    hits.append(i)
            return _finish(hits, "turnover_cash", f"freed={amounts[0]}/{old}-{amounts[0]}/{new}", delta)
    if "stockturn" in q and "net sales" in q and len(amounts) == 6:
        stocks = re.findall(rf"({_N}) items which cost {_AMT} and had a selling price of {_AMT}", q)
        sold = _one(q, rf"({_N}) items were sold which cost {_AMT}, with net sales of {_AMT}")
        if len(stocks) == 2 and "end of the year" in q:
            x, y = [tuple(map(_num, row)) for row in stocks]
            flows = tuple(map(_num, sold.groups()))
            ratios = [2*flows[i]/(x[i]+y[i]) for i in (1, 2, 0)]
            pattern = ", ".join(rf"stockturnrate \({label}\) = ({_N})" for label in ("at cost", "at selling price", "in units"))
            return _vector(c, "turnover_axes", f"flow/mean stock, (units,cost,retail)={flows}, stocks={x},{y}",
                           ratios, pattern)


def _allocation(q, c, amounts, rates):
    if "overhead" in q and "department" in q and not rates:
        if re.search(r"(?:based on|basis of) square feet",q) and len(amounts)==1 and re.search(r"\bareas?\b", q):
            areas = [_num(x) for x in re.findall(rf"({_N}) sq\. ft", q)]
            if len(areas) >= 2 and min(areas)>0 and q.count("sq.") == len(areas):
                charges = [amounts[0]*n/sum(areas) for n in areas]
                return _vector(c, "area_allocation", f"pool={amounts[0]} by area {areas}", charges,
                               ", ".join([_CASH]*len(charges)))
        if re.search(r"ratio of total overhead to (?:the )?total prime cost",q) and len(amounts) == 4 and "direct labor" in q and "materials" in q:
            labor = _num(_one(q, rf"total direct labor(?: costs?)? (?:is |came to )?{_AMT}")[1])
            materials = _num(_one(q, rf"(?:total materials used|cost of materials) (?:are |to |is )?{_AMT}")[1])
            pool = _num(_one(q, rf"total overhead (?:for the month )?(?:is|was) {_AMT}")[1])
            dept = _num(_one(q, rf"department with a prime cost of {_AMT}")[1])
            base = labor + materials
            trace = f"prime cost={labor}+{materials}"
        elif re.search(r"(?:based on|ratio of total overhead to) (?:the )?(?:total )?direct labor",q) and len(amounts) == 3 and "prime cost" not in q:
            pool = _num(_one(q, rf"overhead (?:for [a-z ]+ )?(?:was|is) {_AMT}")[1])
            base = _num(_one(q, rf"(?:total |the )direct labor cost (?:of the [a-z ]+ was )?{_AMT}")[1])
            dept = _num(_one(q, rf"(?:has a labor cost of|whose direct labor costs [a-z ]+were) {_AMT}")[1])
            trace = f"direct labor={base}"
        else:
            return
        if 0 < dept <= base:
            rate = pool/base
            trace += f"; rate={pool}/{base}; share=rate*{dept}"
            if all("%" in s for s in c):
                return _vector(c, "allocation", trace, (100*rate, rate*dept), rf"({_N})%, {_CASH}")
            if "then find the amount" in q:
                return _cash(c, "applied_overhead", trace, rate*dept)
    if "labor-cost savings" in q and len(amounts)==2 and len(rates)==3:
        share, retained, standard = rates
        sales, labor = amounts
        if (share+retained == 1 and "total sales total labor cost" in q and "employer will retain" in q
                and re.search(r"standard .*labor is [\d.]+% of .*sales", q) and "percentage of wages" in q):
            bonus = share*(standard*sales-labor)
            return _vector(c, "gain_share", f"bonus={share}*({standard}*{sales}-{labor}), divide by wages={labor}",
                           (bonus, 100*bonus/labor), rf"{_CASH} and ({_N})%")


def _margins(q, c, amounts, rates):
    if len(rates) == 1 and 0 < rates[0] < 1:
        margin = rates[0]
        if "contribution margin" in q and "target" in q:
            if "target variable manufacturing cost" in q and len(amounts) == 2:
                price = _num(_one(q, rf"selling price [a-z ]*is {_AMT}")[1])
                other = _num(_one(q, rf"variable selling and distribution costs of {_AMT} per unit")[1])
                return _cash(c, "variable_budget", f"{price}*(1-{margin})-{other}", price*(1-margin)-other)
            if "target selling price" in q and "unit costs" in q:
                rows = re.findall(rf"costs variable {_CASH} fixed {_CASH}", q)
                if len(rows) >= 2 and len(rows) == q.count("variable"):
                    unit = sum(_num(v) for v, _ in rows)
                    return _cash(c, "target_price", f"variable costs={unit}; divide by 1-{margin}", unit/(1-margin))
        if len(amounts)==4 and "how many units" in q and re.search(r"profit of [\d.]+% of sales", q):
            cost, price = map(_num, _one(q, rf"buys [a-z ]+ for {_AMT} each and sells them for {_AMT} each").groups())
            commission = _num(_one(q, rf"sales commission of {_AMT} per [a-z]+ sold")[1])
            fixed = _num(_one(q, rf"monthly fixed costs are {_AMT}")[1])
            excess = price*(1-margin)-cost-commission
            if excess > 0 and "monthly" in q and "annual" not in q:
                return _units(c, "target_volume", f"ceil({fixed}/({price}*(1-{margin})-{cost}-{commission}))",
                              math.ceil(fixed/excess))
        if "net sales revenue" in q and "new sales" in q and len(amounts)==2:
            sales = _num(_one(q, rf"has sales of {_AMT} and returns of sales made in prior months of {_AMT}")[1])
            if re.search(r"[\d.]+% of sales will be returned", q):
                return _cash(c, "net_sales", f"current sales less expected returns={sales}*(1-{margin})",
                             sales*(1-margin))
    if "sales mix" in q and "break even" in q and len(amounts)==5 and not rates:
        sale = _one(q, rf"sells ([a-z ]+) for {_AMT} per unit")
        target = re.escape(sale[1])
        ratio = _one(q, rf"sell ({_COUNT}) ([a-z ]+) for every ({_COUNT}) {target} sold")
        b, a = map(_num, ratio.group(1, 3))
        second = _one(q, rf"{re.escape(ratio[2])}s? have a unit variable cost of {_AMT} and sell for {_AMT} per unit")
        cost = _num(_one(q[:ratio.start()], rf"unit variable cost of {_AMT}")[1])
        fixed = _num(_one(q, rf"fixed costs are {_AMT}")[1])
        unit = a*(_num(sale[2])-cost)+b*(_num(second[2])-_num(second[1]))
        if unit > 0 and min(a,b)>0 and re.search(rf"how many {target} (?:need|must)", q):
            return _units(c, "mix_volume", f"{a}:{b} bundle contributes {unit}; fixed={fixed}; count first product",
                          a*math.ceil(fixed/unit))


def _assets(q, c, amounts):
    if "depreciat" in q and not re.search(r"partial year|midyear|change in estimate|impairment",q):
        if len(amounts)==2 and re.search(r"double-? ?declining balance", q) and "carrying amount" in q:
            cost = _num(_one(q, rf"on january 1 at a cost of {_AMT}")[1])
            life = _num(_one(q, rf"useful life of ({_COUNT}) years")[1])
            salvage = _num(_one(q, rf"salvage value of {_AMT}")[1])
            years = 1+_ORD.index(_one(q, r"end of (?:its |the )?([a-z]+) year")[1])
            if years <= life and cost >= salvage and life >= 2 and "before" not in q:
                return _cash(c, "declining", f"max({salvage},{cost}*(1-2/{life})^{years})",
                             max(salvage,cost*(1-2/life)**years))
        if len(amounts)==1 and "straight-line" in q and "no residual value" in q and "book value" in q:
            life = _num(_one(q, rf"last ({_COUNT}) years")[1])
            cost = amounts[0]
            if "first two years" in q and life >= 2:
                loss = cost/life
                return _vector(c, "straight_line", f"annual expense={cost}/{life}, deduct once and twice",
                               (loss,cost-loss,cost-2*loss),
                               rf"{_CASH} per year, {_CASH} after first year, {_CASH} after second year")
        if len(amounts)==2 and re.search(r"total *depreciation.*average *yearly depreciation", q):
            years = _num(_one(q, rf"for *({_COUNT}) years and then sold it for {_AMT}")[1])
            loss = amounts[0]-amounts[1]
            return _vector(c, "annual_loss", f"loss={amounts[0]}-{amounts[1]}, years={years}",
                           (loss,loss/years), rf"{_CASH} and {_CASH}")
        if len(amounts)==3 and "payback period" in q and "what amount did" in q and "discounted" not in q:
            receipt = _one(q, rf"revenues of {_AMT} annually for ({_COUNT}) years")
            expense = _num(_one(q, rf"annual operating expenses of {_AMT}")[1])
            depreciation = _num(_one(q, rf"depreciation expense, included in the operating expenses, is {_AMT} per year")[1])
            period = _num(_one(q, rf"payback period [a-z ]*is ({_N}) years")[1])
            if period <= _num(receipt[2]) and depreciation <= expense and "pay for" in q:
                return _cash(c, "simple_payback", f"cash receipts less cash costs times {period} years; noncash={depreciation}",
                             (_num(receipt[1])-expense+depreciation)*period)
    if "balance sheet" in q and all(s.startswith("total assets ") for s in c):
        asset = r"cash|(?:notes|accounts) receivable|(?:merchandise )?inventory|(?:store )?(?:supplies|fixtures)|furniture and equipment|land|buildings?"
        rows = re.findall(rf"(?:^|[:;] )({asset}|(?:notes|accounts) payable), {_AMT}", q)
        if len(rows) == len(amounts) and len(set(k for k,v in rows)) == len(rows):
            values = [_num(v) for k,v in rows if re.fullmatch(asset,k)]
            return _vector(c,"assets",f"sum resources only {values}",(sum(values),),rf"total assets {_CASH}")


def _ledger(q, c, amounts):
    if "cash-basis" in q and "accrual basis" in q and len(amounts)==3:
        sales = _num(_one(q,rf"credit sales of {_AMT}")[1])
        collection = _one(q,rf"collections of {_AMT} relating to ({_M}) credit sales")
        salaries = _num(_one(q,rf"accrued salaries of {_AMT}")[1])
        delta = sales-_num(collection[1])-salaries
        if (q.count("month ended "+collection[2]+" ") == 2 and _num(collection[1])<=sales
                and ("increase" if delta>0 else "decrease") in q):
            return _cash(c,"accrual",f"credit sales less collections and accrued payroll={delta}",abs(delta))
    if "budget" in q and "cash disbursements" in q and "for purchases" in q:
        month = _one(q,rf"cash disbursements for ({_M}) purchases")[1]
        end = monthrange(2001,_month(month))[1]
        inv, ap = "merchandise inventory", "accounts payable for purchases"
        row = _one(q,rf"{month} budget: sales {_CASH} cost of goods sold {_CASH} "
                   + "".join(rf"{key}- *{month} {day} {_CASH} " for key in (inv,ap) for day in (1,end)))
        _, sold, start, close, owed, unpaid = map(_num,row.groups())
        purchases = sold + close - start
        if purchases >= 0:
            return _cash(c,"paid_purchases",f"purchases={sold}+{close}-{start}; cash={purchases}+{owed}-{unpaid}",
                         purchases+owed-unpaid)
    if "open-to-buy" in q:
        if "planned inventory" in q and len(amounts)==5:
            row = _one(q,rf"({_M}) 1 inventory of {_AMT}, with a planned inventory of {_AMT} for \1 (\d+)")
            if int(row[4]) != monthrange(2001,_month(row[1]))[1]:
                return
            opening, ending = map(_num,row.group(2,3))
            sales = _num(_one(q,rf"plans sales for the month of {_AMT}")[1])
            reduction = _num(_one(q,rf"{_AMT} in planned markdowns")[1])
            committed = _num(_one(q,rf"{_AMT} commitment to purchase inventory")[1])
        elif "present inventory" in q:
            data = _one(q,rf"present inventory at retail \(({_M}) (\d+)\) inventory commitments \(\1 \2\) "
                        rf"planned end-of-month inventory \(\1 (\d+)\) planned sales actual sales "
                        + "planned markdowns actual markdowns " + " ".join([_CASH]*7))
            if not 1<=int(data[2])<=int(data[3])==monthrange(2001,_month(data[1]))[1]:
                return
            opening, committed, ending, planned, sold, markdowns, taken = map(_num,data.groups()[3:])
            sales, reduction = planned-sold, markdowns-taken
        else:
            return
        if min(sales,reduction)>=0:
            return _cash(c,"open_to_buy",f"target+remaining sales+markdowns-stock-orders={ending}+{sales}+{reduction}-{opening}-{committed}",
                         ending+sales+reduction-opening-committed)
    if "gross profit" in q and "cost of goods sold" in q and "additional purchases" in q and len(amounts)==6:
        start = _num(_one(q,rf"started the month [a-z ]+ inventory worth {_AMT}")[1])
        first, second = map(_num,_one(q,rf"additional purchases of [a-z ]+ for {_AMT} and [a-z ]+ costing {_AMT}").groups())
        returned = _num(_one(q,rf"{_AMT} worth was returned [a-z' ]*for credit")[1])
        sales = _num(_one(q,rf"sales totaling {_AMT}")[1])
        end = _num(_one(q,rf"inventory valued at {_AMT}")[1])
        sold = start+first+second-returned-end
        if returned<=first+second:
            return _vector(c,"gross_profit",f"COGS={start}+{first}+{second}-{returned}-{end}; sales={sales}",
                           (sold,sales-sold),rf"cost of goods sold: {_CASH}, gross profit: {_CASH}")
    if "net profit" in q and "on hand as of" in q and "during the month" in q:
        stock = _one(q,rf"for the month of ({_M}): ([a-z]+) on hand as of \1 1, {_AMT}; ")
        end = monthrange(2001,_month(stock[1]))[1]
        last = _one(q,rf"; {stock[2]} on hand as of {stock[1]} {end}, {_AMT}$")
        rows = re.findall(rf"(sales during the month|purchases during the month|rent|salaries|supplies|miscellaneous expenses), {_AMT}",
                          q[stock.end():last.start()])
        if len(set(k for k,_ in rows))==len(rows)==len(amounts)-2:
            items = {k:_num(v) for k,v in rows}
            if "sales during the month" in items and "purchases during the month" in items:
                sales = items.pop("sales during the month")
                costs = _num(stock[3])+sum(items.values())-_num(last[1])
                return _cash(c,"operating_profit",f"sales={sales}, purchases plus expenses adjusted by stock={costs}",sales-costs)
    if "earnings per share" in q and "preferred stock" in q and len(amounts)==2:
        start = _num(_one(q,rf"({_N}) shares of common stock outstanding at january 1")[1])
        issue = _one(q,rf"on ({_M}) 1 it issued ({_N}) additional shares of common stock")
        pref = _one(q,rf"outstanding all year were ({_N}) shares of nonconvertible preferred stock on which a dividend of {_AMT} per share")
        net = _num(_one(q,rf"net income for the year was {_AMT}")[1])
        shares = start+_num(issue[2])*(13-_month(issue[1]))/12
        dividend = _num(pref[1])*_num(pref[2])
        if q.count("shares")==3 and not re.search("stock split|repurchase|treasury",q):
            return _cash(c,"basic_eps",f"common profit={net}-{dividend}; weighted shares={shares}",(net-dividend)/shares)
    if "partners" in q and "profit" in q:
        if "equally" in q and len(amounts)==1 and "each partner's profit" in q:
            names = _one(q, r"^([a-z]+) and ([a-z]+) are partners who share profits and losses equally")
            if names[1]!=names[2] and re.search(r"net profit was \$",q):
                return _vector(c,"equal_shares",f"equal shares of {amounts[0]}",(amounts[0]/2,),rf"{_CASH}(?: each)?")
        if "initial investments" in q and "according to" in q and len(amounts)==3:
            names = _one(q,rf"([a-z]+) invested {_AMT} and ([a-z]+) invested {_AMT}")
            first, second = map(_num,names.group(2,4))
            profit = _num(_one(q,rf"profits for the year were {_AMT}")[1])
            if names[1]!=names[3]:
                fmt = " and ".join(rf"{name}'s? share is {_CASH}" for name in names.group(1,3))
                matches = []
                target = (profit*first/(first+second),profit*second/(first+second))
                for i, s in enumerate(c):
                    if re.fullmatch(rf"both {names[1]} and {names[3]} receive equal shares",s):
                        pair = (profit/2,profit/2)
                    elif m:=re.fullmatch(fmt,s):
                        pair = tuple(map(_num,m.groups()))
                    else:
                        return
                    if pair==target:
                        matches.append(i)
                return _finish(matches,"capital_shares",f"divide {profit} in ratio {first}:{second}",target)
        if "in proportion" in q and "investment" in q and len(amounts)==4:
            row = _one(q,rf"three partners - ([a-z]+), ([a-z]+), and ([a-z]+) - invested {_AMT}, {_AMT}, and {_AMT}, respectively")
            who = _one(q,r"should ([a-z]+) receive")[1]
            profit = _num(_one(q,rf"net profit [a-z ]+ was {_AMT}")[1])
            capital = dict(zip(row.groups()[:3],map(_num,row.groups()[3:])))
            if len(capital)==3 and who in capital:
                return _cash(c,"capital_share",f"profit times capital share={profit}*{capital[who]}/{sum(capital.values())}",
                             profit*capital[who]/sum(capital.values()))


def _timing(q, c, amounts, rates):
    if "declining-balance" in q and "depreciation" in q and len(amounts)==2 and len(rates)==1:
        cost, floor = amounts
        life = int(_num(_one(q,rf"estimated life of ({_COUNT}) years")[1]))
        salvage = _num(_one(q,rf"salvage value is {_AMT}")[1])
        if (floor != salvage or not cost >= floor or not 1<=life<=25 or not 0<rates[0]<1
                or "depreciation for each year" not in q or not re.search(r"for [a-z]+ rate of depreciation",q)):
            return
        values = []
        book = cost
        for _ in range(life):
            expense = min(book*rates[0],book-floor)
            values.append(expense)
            book -= expense
        return _vector(c,"annual_schedule",f"opening={cost} rate={rates[0]} floor={floor}",
                       values,", ".join([_CASH]*life))
    if rates:
        return
    if "prepayment" in q and "calendar year-end" in q and "adjusting journal entry" in q:
        # An initially expensed payment is reversed only for service months
        # that remain beyond the reporting date.
        if len(amounts)!=2 or amounts[0]!=amounts[1] or "performed evenly" not in q:
            return
        service = _one(q,rf"({_COUNT})[- ]?month period from ({_M}) 1, year (\d+), through ({_M}) (\d+), year (\d+)")
        length = _num(service[1])
        start, end = _month(service[2]), _month(service[4])
        year = int(service[3])
        if (int(service[6])!=year+1 or length!=13-start+end or int(service[5])!=monthrange(2001,end)[1]
                or not q.endswith(f"year {year} financial statements")
                or f"did not record any additional journal entries in year {year}" not in q):
            return
        payment = _one(q,rf"on ({_M}) (\d+), year {year}, [a-z -]+paid {_AMT} for services")
        month = _month(payment[1])
        if (month>=start or not 1<=int(payment[2])<=monthrange(2001,month)[1]
                or not re.search(rf"expensed the {_AMT} cash payment in {payment[1]}, year {year}, to its services expense",q)):
            return
        amount = amounts[0]*end/length
        pattern = rf"debit prepaid services and credit services expense for {_CASH}"
        hits = [i for i,s in enumerate(c) if (m:=re.fullmatch(pattern,s)) and _num(m[1])==amount]
        return _finish(hits,"defer_expense",f"Dr prepaid Cr expense: {amounts[0]}*{end}/{length}",amount)
    if "consigned inventory" in q and "balance sheet" in q and len(amounts)==4:
        owner = _one(q,r"^([a-z]+) co\.")[1]
        date = _one(q,rf"no sales of consigned goods were made through ({_M} \d+ year \d+)")[1]
        if not q.endswith(f"in {owner}'s {date} balance sheet"):
            return
        sent = _one(q,rf"inventory shipped on consignment to ([a-z]+) co\. {_AMT} freight paid by {owner} {_AMT}")
        received = _one(q,rf"inventory received on consignment from ([a-z]+) co\. {_AMT} freight paid by \1 {_AMT}")
        if owner not in (sent[1],received[1]):
            return _cash(c,"consigned",f"owned goods shipped plus freight={sent[2]}+{sent[3]}",
                         _num(sent[2])+_num(sent[3]))


def infer(question: str, choices: tuple[str, ...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question,str) or not 1<=len(question)<=960 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or not all(isinstance(s,str) and 1<=len(s)<=240 for s in choices)):
        return None
    q = _clean(question)
    if "$" not in q and "inventory turnover" not in q:
        return None
    guard = q.replace("did not record any additional journal entries", "") if "prepayment" in q else q
    if re.search(r"[-−] *\$|\$[-−]|\b(?:not|never|except|false|tax|taxes|incorrect|illegal|without|exclude|unless)\b",guard):
        return None
    if re.search(r"[\d.] (?:million|thousand|billion)\b|(?:minus|negative) \$|-\d+%|\(\$",q):
        return None
    c = tuple(map(_clean, choices))
    amounts = tuple(_num(x) for x in re.findall(_AMT,q))
    rates = tuple(_num(x)/100 for x in re.findall(rf"({_N}) *%",q))
    if len(amounts)!=q.count("$") or len(rates)!=q.count("%") or not all(c):
        return None
    try:
        if not rates:
            for solve in (_stock,_ledger,_assets):
                result = solve(q,c,amounts)
                if result:
                    return result
        return _allocation(q,c,amounts,rates) or _margins(q,c,amounts,rates) or _timing(q,c,amounts,rates)
    except (ValueError,ArithmeticError):
        return None
