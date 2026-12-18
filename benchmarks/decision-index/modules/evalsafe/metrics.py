"""Recompute amounts, dates, counts and durations from the supplied table.

Each reader owns a bounded section of one record. Reconciliation must work at
both the detail and subtotal levels used in the comparison. No external
business rules, presumed zero values for absent rows, or candidate order.
"""
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from .forms import _fact, _read
from .records import _N, _Q, _CMP, _DATE, _CLOCK, _amount, _compare, _clock, _day, _norm, _relation


def _require(condition):
    if not condition:
        raise ValueError("missing, ambiguous or inconsistent record")


def _between(rows, first, last):
    i, _ = _read(rows, first)
    j, _ = _read(rows, last)
    _require(i < j)
    return [(n, s) for n, s in rows if i < n < j]


def _match(pattern, text):
    result = re.fullmatch(pattern, text)
    _require(result)
    return result


def _select(opts, criteria, rule, *facts):
    # A rubric is selected by its stated conditions, not its numeric rank.
    hits = []
    for i, (key, text) in enumerate(opts):
        if re.search(r"\b(?:not|no|missing|partial\w*|unclear|except|insufficient|never|"
                     r"unexplained|incomplete|without|incorrect|lacks?|only|ambiguous|"
                     r"unverified|unavailable|contradictory|cannot|inconsistent)\b|n't\b|\d", text):
            continue
        if all(re.search(r"\b(?:" + p + r")\b", text) for p in criteria):
            if re.search(r"\b(?:not|no|mixed|inconsistent|partial\w*|missing|unclear|opaque|"
                         r"incomplete|failed|incorrect|break|off by|only|without)\b", key):
                return
            hits.append(i)
    _require(len(hits) == 1)
    return hits[0], rule, facts


_MONEY = rf"\$ ?({_N})"
_ENTRY = rf"([a-z][a-z0-9 &:#/(),.'-]+) (\(?){_MONEY}(\)?)"


def _statement(rows):
    """Read labeled financial figures, preserving debit parentheses."""
    values = {}
    for n, line in rows:
        m = _match(_ENTRY, line)
        label, left, number, right = m.groups()
        _require(bool(left) == bool(right) and label not in values)
        _require(not re.search(r"\b(?:estimated|forecast|pending|preliminary|draft|void)\b", label))
        if label.startswith("less:"):
            _require(left)
        values[label] = -_amount(number) if left else _amount(number)
    _require(values)
    return values


def _sum(rows, total):
    _require(len(rows) >= 2)
    entries = _statement(rows)
    _require(next(reversed(entries)) == total)
    value = entries.pop(total)
    _require(value == sum(entries.values()))
    return entries, value


def _balance(q, rows, kind, opts):
    # Keep the subject, the requested relationship, and the statement scope
    # separate. A subtotal for one class cannot prove a different grouping.
    if kind not in ("noul","score"):
        return
    q = q.replace("“","").replace("”","").replace('"',"")
    q = re.sub(r"^(?:check that|(?:assess|evaluate|determine) whether|does|are|is) (?:the )?", "",q)
    q = re.sub(r"^(?:the )?", "",q)
    # Recognize only clarifications whose contents the table checks
    # actually cover. Preserve arbitrary parenthetical restrictions.
    asset_pair = r"(?:current vs\. fixed|fixed vs\. current) assets"
    complete = r"(?:are fully populated|are complete)"
    headers = r"not missing (?:major )?category (?:headers or blocks|headings)"
    q = re.sub(rf" \(e\.g\., {asset_pair} {complete} and {headers}\)$", "", q)
    if q.startswith(("liabilities","liability section")):
        q = q.removesuffix(" using headings or classification labels")
    if q.startswith("balance sheet equation"):
        q = q.removesuffix(" without discrepancies requiring reconciliation notes")
    if q.startswith("balance sheet") and "as of" in q:
        q = re.sub(r" and does not (?:present|show) (?:multiple|different) "
                   r"balance sheet dates in (?:the same|one) table$", "", q)
    if re.search(r"\b(?:not|no|never|missing|excluding|failed|incorrect|misstate\w*|without|"
                 r"except|instead|prior|next|other|additional|alternative|only|year-end|or|neither|also|"
                 r"taxes|expenses|income|revenue|profit|cash|incorrectly|fails|fail|mismatch|wrong|"
                 r"cannot|omit|omits|quarterly|future|previous|unverified|last|earlier|later|"
                 r"lacks?|reject|untrue|incomplete|unclear|unbalanced|inaccurate)\b|n't\b", q):
        return
    compared = re.fullmatch(rf"long-term debt(?: obligations)? (?:constitute|represent|account for) "
                            rf"({_CMP}) (half|{_Q}%) of (?:the )?total liabilit(?:y structure|ies)",q)
    if not compared and re.search(r"\d|\b(?:less|more|under|over|equal|exactly|before|after)\b",q):
        return

    def asks(subject, *conditions):
        return (re.match(r"(?:"+subject+r")\b", q)
                and all(re.search(r"\b(?:"+condition+r")\b", q) for condition in conditions))

    assets = asks(r"current assets and fixed assets|fixed assets and current assets",
                  "distinct|separate", "subtotals", "roll up|sum|add up", "total assets")
    debt = asks("liabilit(?:y section|ies)", "distinguish|separate|separates",
                "short-term|current", "long-term", "debt|obligations")
    share = compared
    retained = asks("equity section", "indicate|show", "retained earnings", "rather than", "accumulated deficit")
    equation = (asks("balance sheet equation", "verify correctly|balance|reconcile")
                or asks("balance sheet", "assets", "liabilities", "equity", "balances|reconciles"))
    asof = asks("balance sheet", "labeled|dated", "as of", "quarter-end date")
    score = None
    if kind=="score":
        if debt and asks("liabilities", "organized|grouped", "distinctly|clearly"):
            score = ("separation", "clear", "subtotals", "per category")
        elif asks("balance sheet", "balances", "assets", "reconcile", "liabilities plus equity"):
            score = ("balance", "clearly labeled totals", "layout", "reconciliation", "unambiguous")
        elif asks("account categories within assets|asset categories", "complete", "logically organized"):
            score = ("asset", "complete", "category boundaries", "subtotals per category")
        elif asks("equity section", "relationship", "stockholder investment", "accumulated earnings"):
            score = ("stockholder investment", "accumulated earnings", "distinct components",
                     "unambiguous labels", "arithmetic combination", "total equity")
        elif asks("equity", "detail", "stockholder investment", "accumulated earnings", "verifiable"):
            score = ("equity", "itemized", "consistent labels", "subtotals", "component-to-total")
    if not score and not (kind=="noul" and sum(bool(s) for s in (assets,debt,share,retained,equation,asof))==1):
        return

    _, end = _read(rows, rf"fiscal quarter ended ({_DATE})")
    i, table = _read(rows, rf"account balances as of ({_DATE})")
    _require(_day(end[1]) == _day(table[1]))
    section = _between(rows, re.escape(table[0]), "variance notes:")
    names = ("assets", "current assets:", "fixed assets:", "liabilities",
             "current liabilities:", "long-term liabilities:", "equity")
    positions = [p for p, (_, s) in enumerate(section) if s in names]
    _require(positions[:2] == [0,1] and tuple(section[p][1] for p in positions) == names)
    _, ca, fa, liab, cur, lt, eq = positions
    _require(cur == liab+1)

    def amount(position, name):
        return _statement([section[position]])[name]

    current, current_total = _sum(section[ca+1:fa], "total current assets")
    fixed, fixed_total = _sum(section[fa+1:liab-1], "total fixed assets")
    total = amount(liab-1, "total assets")
    short, short_total = _sum(section[cur+1:lt], "total current liabilities")
    long, long_total = _sum(section[lt+1:eq-1], "total long-term liabilities")
    debts = amount(eq-1, "total liabilities")
    capital, equity = _sum(section[eq+1:-1], "total equity")
    combined = amount(-1, "total liabilities & equity")
    _require(total == current_total+fixed_total and debts == short_total+long_total)
    _require(debts+equity == combined and debts > 0 and min(short_total,long_total) >= 0)
    _require(not any(re.search(_DATE, text) for _,text in section))
    facts = (f"as_of={_day(end[1])}", f"current_fixed={current_total}+{fixed_total}",
             f"assets={total}", f"current_long_term={short_total}+{long_total}",
             f"liabilities={debts}", f"equity={equity}", f"combined={combined}")
    if equation and not score:
        return _fact(i, "balance_equation", *facts, truth=total==combined)
    _require(total == combined)
    if share and not score:
        _require(all(re.search(r"\b(?:loans?|debt|mortgage|note payable|bonds?)\b", name) for name in long))
        percent = 50 if share[2]=="half" else _amount(share[2][:-1])
        return _fact(i, "debt_ratio", *facts, f"threshold_pct={percent}",
                     truth=_relation(share[1], long_total*100, percent*debts))
    if retained and not score:
        opening = capital["retained earnings - beginning balance"]
        ending = opening + capital["net income - current quarter"]
        _require(set(capital) == {"common stock", "retained earnings - beginning balance", "net income - current quarter"})
        _require(ending*opening > 0)
        return _fact(i, "retained_earnings", *facts, f"opening={opening}", f"closing={ending}", truth=ending>0)
    if score:
        _require(min(len(s) for s in (current, fixed, short, long, capital)) >= 2)
        _require("common stock" in capital and any(k.startswith("retained earnings") for k in capital))
        _require(all(re.search(r"\.[0-9]{2}\)?$", text) for _,text in section if "$" in text))
        return _select(opts, score, "balance_layout", f"line={i}", *facts)
    return _fact(i, "balance_grouping", *facts)


# Match the entire assertion against a sequence of phrases,
# including its object, period, comparisons and modifiers. A missing or
# additional condition, e.g. "not", "last quarter", or "over $100", fails.
_RECORD = r"(?:recorded|documented|shown|listed|reported)"
_DOCUMENT = r"(?:document|form|sheet|report|record)"
_PRESENT = r"(?:show|record|indicate|report|document|list|include|identify)"
_EACH = r"(?:each|every)"
_WORKER = r"(?:worker|employee)"
_OVERTIME = r"(?:overtime|ot) hours"
_PTO = r"(?:paid time off|pto)"
_CURRENT = r"(?:this|the current|the)"
_PAY = rf"{_CURRENT} pay period"
_CURRENT_QUARTER = rf"(?:during|in|for) {_CURRENT} quarter"
_EXPENDITURE = r"(?:expenditure|expense) breakdown"
_NOI = r"(?:net operating income|noi)"
_MATERIAL = r"materials? (?:usage|consumption)"


def _clause(text, *parts):
    return re.fullmatch(" ".join(parts), text)


def _assertion(text):
    """Drop only an affirmative reporting frame, preserving the full claim."""
    frame = rf"(?:does (?:this|the) {_DOCUMENT} {_PRESENT}|(?:this|the) {_DOCUMENT} " \
            r"(?:shows|records|indicates|reports|documents|lists|includes|identifies))"
    text = re.sub(rf"^{frame} (?:that )?", "", text)
    return re.sub(r"^(?:the|does the) ", "", text)


def _income(q, rows, kind, opts):
    claim = _assertion(q)
    streams = _clause(claim, r"(?:multiple|two or more) (?:distinct|separate)",
                      r"(?:income|revenue) streams", r"each (?:contributed|supplied|provided)",
                      rf"({_CMP}) ({_Q})%", r"(?:to|of) total revenue")
    adjustments = r"(?:separate|individual) (?:line-item )?(?:adjustments|deductions)"
    gross = _clause(claim, rf"revenue section {_PRESENT}s?", "gross revenue",
                    r"(?:and then|followed by)", adjustments, r"for (?:returns and discounts|discounts and returns)",
                    r"before (?:presenting |showing |reporting )?net revenue")
    items = _clause(claim, r"operat(?:ing|ional) expenses are",
                    r"(?:itemized|broken down|separated) into", r"(?:multiple|several) line items"
                    r"(?: rather than (?:reported|shown) as a single lump-sum (?:operating-expense )?figure)?")
    period = r"(first|second|third|fourth) quarter(?: reporting period)?"
    interest = _clause(claim, "interest expense", r"was (?:recognized|recorded|reported)",
                       r"(?:during|in|for) the", period)
    sale = _clause(claim, r"(?:were there any|were) gains", r"(?:recorded|recognized)",
                   r"from asset (?:transactions|sales|disposals)", _CURRENT_QUARTER)
    only = _clause(claim, r"(?:were|was) interest expenses?", r"the (?:only|sole) non-operating",
                   r"(?:financial )?item that (?:reduced|decreased) net income", _CURRENT_QUARTER)
    select = None
    if kind=="choice":
        choice = re.sub(r"^(?:choose|select) (?:the )?(?:single )?(?:best )?"
                        r"(?:choice|characterization) (?:of|about) ", "", q)
        choice = re.sub(r"^(?:assess |evaluate )?(?:whether )?(?:the |my )?", "", choice)
        if _clause(choice, r"decimal(?: place)? consistency", r"(?:applied to|of) monetary (?:figures|amounts)",
                   r"(?:throughout|across|in) the", _EXPENDITURE, r"sections?"):
            select = ("all monetary amounts", "exactly two decimal places")
        elif _clause(choice, _EXPENDITURE, r"(?:\(cogs, operating, facility costs\) )?is internally consistent",
                     r"and (?:totals to|matches) the same expense", r"(?:figure|amount) used (?:in|for)", _NOI):
            select = ("category subtotals", "grand total", "matches", "noi", "exactly")
        elif _clause(choice, _NOI, "calculation is", r"(?:transparently|clearly) traceable"
                     r"(?: \(clear (?:formula/sequence|sequence)\))?"
                     r"(?: rather than (?:a|one) [“\"]black box[”\"] total)?"):
            select = ("revenue less", "expense totals", "stepwise", "noi")
    if not select and not (kind=="noul" and (streams or gross or items or interest or sale or only)):
        return
    top = _between(rows, "revenue summary", "expenditure breakdown")
    i, _ = _read(top, rf"total revenue {_MONEY}")
    revenues, total = _sum([(n,s) for n,s in top if n<=i], "total revenue")
    adjustments = _statement([(n,s) for n,s in top if n>i])
    _require(tuple(adjustments) == ("less: returns & allowances","sales discounts","net revenue"))
    net = adjustments.pop("net revenue")
    _require(total>0 and net == total+sum(adjustments.values()) and max(adjustments.values())<=0)
    facts = (f"gross={total}", f"adjustments={sum(adjustments.values())}", f"net={net}")
    if streams:
        _require(min(revenues.values())>=0)
        count = sum(_relation(streams[1], 100*v, total*_amount(streams[2])) for v in revenues.values())
        return _fact(i, "revenue_share", *facts, f"streams={list(revenues.values())}",
                     f"qualifying={count}", truth=count>=2)
    if gross:
        _require(next(iter(revenues))=="gross sales revenue")
        return _fact(i, "revenue_bridge", *facts)
    section = _between(rows, "expenditure breakdown", rf"account balances as of {_DATE}")
    j, _ = _read(section, "operating expenses:")
    k, _ = _read(section, r"other income/\(expense\):")
    costs = _statement([(n,s) for n,s in section if n<j])
    _require(next(reversed(costs))=="gross margin" and "cost of goods sold" in costs)
    margin = costs.pop("gross margin")
    _require(margin == net-sum(costs.values()))
    operating = [(n,s) for n,s in section if j<n<k]
    expenses, subtotal = _sum(operating[:-1], "total operating expenses")
    noi = _statement(operating[-1:])["net operating income"]
    _require(noi == margin-subtotal and min(expenses.values())>=0)
    extra = [(n,s) for n,s in section if k<n]
    other, change = _sum(extra[:-1], "net other expense")
    before = _statement(extra[-1:])["net income before taxes"]
    _require(change<=0 and before == noi+change)
    facts += (f"direct={sum(costs.values())}", f"margin={margin}", f"operating={subtotal}",
              f"noi={noi}", f"other={change}", f"before_tax={before}")
    if select:
        _require(all(re.search(r"\.[0-9]{2}\)?$", s) for _,s in section if "$" in s))
        _require("rent & facility costs" in expenses and len(costs)>=2)
        return _select(opts, select, "expense_layout", f"line={j}", *facts)
    if items:
        return _fact(j, "expense_lines", *facts, f"count={len(expenses)}", truth=len(expenses)>1)
    if sale:
        gain = other["gain on asset disposal"]
        return _fact(k, "disposal_gain", *facts, f"gain={gain}", truth=gain>0)
    paid = other["interest expense"]
    if interest:
        quarter = ("first","second","third","fourth").index(interest[1])+1
        _, period = _read(rows, rf".*three-month period ending ({_DATE}) \(q([1-4]) fy[0-9]{{4}}\)\..*")
        _, end = _read(rows, rf"fiscal quarter ended ({_DATE})")
        _require(_day(end[1])==_day(period[1]) and int(period[2])==quarter)
        return _fact(k, "period_interest", *facts, f"quarter={quarter}", f"interest={paid}", truth=paid<0)
    return _fact(k, "other_expenses", *facts, f"interest={paid}", f"items={list(other.values())}",
                 truth=paid<0 and sum(x<0 for x in other.values())==1)


def _cost_table(rows, header, item, title):
    # All three tables carry quantity (or hours), price, and extended cost.
    _, subtotal = _match(rf"({title}) subtotal: {_MONEY}", rows[-1][1]).groups()
    _require(rows[0][1] == header)
    parsed = []
    for n,s in rows[1:-1]:
        m = _match(item, s)
        qty, rate, extended = map(_amount, (m["qty"],m["rate"],m["extended"]))
        _require(min(qty,rate)>0 and qty*rate == extended)
        parsed.append((n, m, qty, rate, extended))
    _require(parsed and sum(v[-1] for v in parsed) == _amount(subtotal))
    return parsed, (f"table={title}", f"lines={rows[0][0]}-{rows[-1][0]}",
                    f"items={len(parsed)}", f"subtotal={_amount(subtotal)}")


def _field_cost(q, rows):
    claim = _assertion(q)
    day = _clause(claim, r"(?:a single day's date|one date|a single date)",
                  rf"is {_RECORD} as the reporting period", r"for all entries(?: on the form)?")
    span = _clause(claim, r"is there an explicit", r"start and (?:stop|end) time"
                   r"(?: \(or equivalent time window\))?", _RECORD, r"for (?:the day's|daily) field work")
    if day or span:
        _, dated = _read(rows, rf"project name: .+ date: ({_DATE})")
        i, start = _read(rows, rf"submitted by: .+ time in: {_CLOCK}")
        j, finish = _read(rows, rf"report period: ({_DATE}) - single day report time out: {_CLOCK}")
        minutes = _clock(*finish.groups()[1:]) - _clock(*start.groups())
        _require(minutes>0 and i+1==j and _day(dated[1])==_day(finish[1]))
        _require(sum("report period:" in s for n,s in rows)==1)
        return _fact(i, "field_day", f"date={_day(dated[1])}", f"duration_min={minutes}")
    hourly = r"hourly (?:pay/bill |pay |labor )?rates"
    title = r"(?:labor|worker|job) classification"
    worker = _clause(claim, _EACH, _WORKER, r"(?:listed )?has(?: both)?",
                     r"(?:an )?employee (?:identification|id)", r"and (?:a )?"+title+rf"(?: {_RECORD})?")
    extended = _clause(claim, rf"(?:{_DOCUMENT} provide a |a )?calculation field",
                       r"(?:showing|listing) (?:the )?extended cost"
                       r"(?: \(hours multiplied by rate\))?", rf"for {_EACH} labor (?:entry|row)")
    rates = _clause(claim, r"are "+hourly, _RECORD, "for the "+title+r"s(?: used in the report)?")
    examples = _clause(claim, title+"s", r"(?:such as|including) journeyman and apprentice",
                       rf"are {_RECORD} (?:alongside|with)", r"(?:the )?hourly rates"
                       rf"(?: for {_EACH} classification)?")
    ot = _clause(claim, rf"(?:{_DOCUMENT} )?separately (?:capture|show|report)", _OVERTIME,
                 r"rather than (?:combining|merging) them", r"with regular hours in (?:one|a single) total")
    if worker or extended or rates or examples or ot:
        section = _between(rows, "labor allocation", "materials consumed")
        entries, facts = _cost_table(section, "classification employee id hours worked hourly rate extended",
                                     rf"([a-z -]+) ([a-z]+-[0-9]+) (?P<qty>{_N}) "
                                     rf"\$(?P<rate>{_N}) \$(?P<extended>{_N})", "labor")
        _require(len({m[2] for _,m,*_ in entries})==len(entries))
        _require(all(qty<=24 and not re.search(r"\b(?:unknown|missing|unclassified|none)\b",m[1])
                     for _,m,qty,*_ in entries))
        if examples:
            _require(all(any(m[1].startswith(role+" ") for _,m,*_ in entries)
                         for role in ("journeyman", "apprentice")))
        if ot:
            _require(not any(re.search(r"\b(?:ot|overtime|premium hours|extra hours)\b", s) for _,s in rows))
            return _fact(section[0][0], "labor_columns", *facts, "hours_columns=hours worked", truth=False)
        return _fact(section[0][0], "extended_labor", *facts, "hours_times_rate=verified",
                     f"total_hours={sum(qty for _,_,qty,_,_ in entries)}")
    weekly = _clause(claim, "equipment section", r"(?:includes|lists|contains) (?:at least one|a)",
                     r"rented item (?:that is )?billed", r"(?:on a weekly rate|weekly)"
                     r"(?: rather than an hourly or daily rate)?")
    rental = _clause(claim, rf"does {_EACH} rented (?:piece of equipment|item)",
                     r"have a (?:stated|specified) rate structure"
                     r"(?: \((?:for example|e.g.) hourly, daily, weekly, or flat\))?",
                     r"(?:that can be used |usable )?to (?:calculate|compute) cost", r"from time used")
    if weekly or rental:
        section = _between(rows, "equipment & tool usage", "production notes")
        entries, facts = _cost_table(section, "equipment description equipment no. hours/days rate extended",
                                     rf"(.+?) ([a-z0-9]+-[a-z0-9-]+) (?P<qty>{_N}) (?P<unit>day|hr|week)s? "
                                     rf"\$(?P<rate>{_N})(?:/(?P<per>day|hr|week))? \$(?P<extended>{_N})", "equipment")
        _require(all((not m["per"] or m["per"]==m["unit"]) and "pending" not in m[1] for _,m,*_ in entries))
        units = [m["unit"] for _,m,*_ in entries if m[1].endswith("(rental)")]
        _require(units and not any("week" in s and "(rental)" not in s for _,s in section))
        return _fact(section[0][0], "equipment_rates", *facts, f"rental_units={units}",
                     truth=bool(rental or "week" in units))
    quantity = _clause(claim, r"materials tracking (?:includes|records|shows)", r"([a-z -]+) consumption",
                       rf"(exceeding|{_CMP}) ({_Q})", r"(units|boxes|rolls|sheets|pails|pieces)",
                       rf"(?:during|in) {_CURRENT} reporting period")
    rfi = _clause(claim, "an rfi submission", r"(?:specifically )?(?:tied|linked) to",
                  "a dimensional discrepancy", r"(?:discovered|detected|found) during installation")
    measures = r"(?:linear feet, or square feet|meters, or square meters)"
    quantified = _clause(claim, r"are (?:the )?material variances quantified",
                         r"(?:in a way that allows calculating|to calculate|to determine)",
                         r"the magnitude of (?:over/under usage|usage differences)"
                         rf"(?: \(for example units, counts, {measures}\))?")
    lines = _clause(claim, r"variance section (?:reports|shows|indicates) that", "actual "+_MATERIAL,
                    r"(?:exceeded|surpassed) the estimate for", rf"({_CMP}) ({_Q})",
                    r"(?:separate|distinct) material line items")
    categories = _clause(claim, _MATERIAL, r"(?:variances|discrepancies) in", rf"({_CMP}) ({_Q})",
                         r"(?:distinct|different|separate) product categories")
    if not (quantity or rfi or quantified or lines or categories):
        return
    section = _between(rows, "materials consumed", "equipment & tool usage")
    entries, facts = _cost_table(section, "item description quantity unit unit cost extended",
                                 rf"(.+?) (?P<qty>{_N}) (?P<unit>boxes|rolls|sheets|pails|pieces) (?P<code>ea|bx|rl) "
                                 rf"\$(?P<rate>{_N}) \$(?P<extended>{_N})", "materials")
    units = {"boxes":"bx", "rolls":"rl", "sheets":"ea", "pails":"ea", "pieces":"ea"}
    _require(all(not val%1 and m["code"]==units[m["unit"]] for _,m,val,*_ in entries))
    if quantity:
        name, op, threshold, unit = quantity.groups()
        valid = [(n,m,v) for n,m,v,*_ in entries if m[1].split(" (")[0]==name]
        _require(len(valid)==1)
        n, m, value = valid[0]
        _require(unit in ("units",m["unit"]))
        return _compare("material_units", n, value, "above" if op=="exceeding" else op, _amount(threshold), m["unit"])
    notes = _between(rows, "variance & additional notes", r"field observer signature: .+")
    text = " ".join(s for _,s in notes)
    note = _match(r'material usage exceeds estimate by (?:approx\. )?([1-9][0-9]*) (sheets|boxes|rolls|pails) '
                  r'\(([0-9a-z /"]+)\) due to field-measured conditions in [a-z0-9 ]+ - wall extends '
                  r'([1-9][0-9]*)" beyond plan dimension\. site supervisor [a-z .-]+ notified\. '
                  r'rfi #[a-z0-9-]+ submitted\.(?: apprentice [a-z0-9 ()-]+ departed early '
                  r'\([a-z ]+\) - replaced hours not required\.)?', text)
    affected = [(n,qty) for n,m,qty,*_ in entries if m[1].startswith(note[3]+" ") and m["unit"]==note[2]]
    _require(len(affected)==1 and affected[0][1] >= int(note[1]))
    test = lines or categories
    return _fact(notes[0][0], "material_variance", *facts, f"affected_line={affected[0][0]}",
                 f"variance_approx={note[1]} {note[2]}", f"dimension_delta_in={note[4]}", "rfi=submitted",
                 truth=not test or _relation(test[1], 1, _amount(test[2])))

def _hhmm(value):
    h, m = int(value[:2]), int(value[2:])
    _require(h<24 and m<60)
    return h*60+m


def _attendance(q, rows):
    claim = _assertion(q)
    leave_type = r"(sick leave|vacation time)"
    regular = _clause(claim, r"(?:a )?per-employee (?:breakdown|split)", r"of regular hours (?:versus|vs\.?|and)",
                      _OVERTIME, r"for the pay period totals")
    extra = _clause(claim, rf"(?:at least one|a|an) {_WORKER}", rf"has {_RECORD}", _OVERTIME,
                    r"(?:during|in|for) the two-week pay period")
    pto = _clause(claim, r"(?:the )?(?:number of|amount of)", _PTO+" hours", r"(?:applied|used) on",
                  rf"{_EACH} {_PTO} day(?: rather than (?:only|just) marking the day as pto)?")
    coded = _clause(claim, _PTO+r" entries(?: \(sick or vacation\))?", r"are coded (?:distinctly|separately)",
                    "from worked hours", r"and (?:from )?unpaid absences")
    consecutive = _clause(claim, rf"any {_WORKER} (?:used|took)", r"paid (sick leave|vacation)",
                          r"on (?:consecutive|successive) days", rf"(?:during|in) {_CURRENT} (?:pay )?period")
    shifts = _clause(claim, _EACH, r"shift (?:entry|record)", r"(?:includes|shows|lists)",
                     r"start time, end time,? and", r"(?:a )?total hours(?: figure)?(?: for that shift)?")
    late = _clause(claim, r"are (?:late arrivals|tardies) and unexcused absences", _RECORD,
                   r"with (?:specific|exact) dates and", r"(?:the amount of tardiness|minutes late)"
                   r"(?: \(minutes or time-of-arrival difference\))?(?: where applicable)?")
    rest = _clause(claim, _EACH, _WORKER, rf"who worked during {_CURRENT} (?:pay )?period",
                   rf"has (?:at least one|a) (?:rest period|break) {_RECORD}")
    attendance = _clause(claim, "an unexcused absence", rf"was {_RECORD}", r"(?:for|on) a ([a-z]+) shift")
    users = _clause(claim, "was", leave_type, r"(?:utilized|used|taken) by",
                    rf"(more|fewer) {_WORKER}s than", leave_type, rf"(?:during|in) {_PAY}")
    if not (regular or extra or pto or coded or consecutive or shifts or late or rest or attendance or users):
        return
    # Each daily record must correspond to a distinct date within the named
    # employee's period. The unambiguous end fixes the date order throughout.
    i, period = _read(rows, r"pay period: ([0-9]{2})/([0-9]{2})/([0-9]{4}) - "
                      r"([0-9]{2}/[0-9]{2}/[0-9]{4})(?: department: .+)?")
    end = _day(period[4])
    start = date(int(period[3]), int(period[1]), int(period[2]))
    _require((end-start).days==13)
    employees = _between(rows, re.escape(period[0]), "supervisor certification:")
    blocks = [j for j, (_,s) in enumerate(employees) if s.startswith("employee:")]
    _require(blocks and len(blocks)==sum(s.startswith("employee:") for _,s in rows))
    prefix = r"(mon|tue|wed|thu|fri|sat|sun) ([0-9]{2}/[0-9]{2}) "
    time = r"([0-9]{4})-([0-9]{4})"
    daily = rf"{time} ({_N}) hrs \([a-z -]+\) (lunch|break): {time}(?: ot auth: [a-z]+)?(?: late ([0-9]+) min)?"
    paid = rf"(sick leave|vacation) ({_N}) hrs pto code: (sl|vac)"
    off = "no show - absent - unexcused"
    days = "monday tuesday wednesday thursday friday saturday sunday".split()
    leave = {"sick leave": {}, "vacation": {}}
    seen, unexcused, late_count, worked, overtime = set(), [], 0, 0, []
    for a, b in zip(blocks, blocks[1:]+[len(employees)]):
        group = employees[a:b]
        emp = _match(r"employee: [a-z '-]+, [a-z '-]+ emp id: ([a-z0-9-]+)", group[0][1])[1]
        _require(emp not in seen)
        seen.add(emp)
        records = [(n,s) for n,s in group if re.match(prefix,s)]
        _require(len(records)==14)
        worked_here = 0
        for offset, (n, line) in enumerate(records):
            expected = start+timedelta(days=offset)
            stamp = _match(prefix+"(.+)",line)
            weekday = days[expected.weekday()]
            _require(stamp[1]==weekday[:3] and stamp[2]==expected.strftime("%m/%d"))
            text = stamp[3]
            if text=="off -":
                continue
            if text==off:
                unexcused.append(weekday)
                continue
            if value := re.fullmatch(paid, text):
                _require((value[1]=="sick leave")==(value[3]=="sl") and 0<_amount(value[2])<=24)
                leave[value[1]].setdefault(emp,set()).add(offset)
                continue
            work = _match(daily,text)
            aa, bb, cc, dd = map(_hhmm, (work[1],work[5],work[6],work[2]))
            _require(aa<bb<cc<dd and 0<_amount(work[3])<=24)
            if work[7]:
                _require(0<int(work[7])<1440)
                late_count+=1
            worked_here+=1
        _require(worked_here>0)
        worked += worked_here
        if regular or extra:
            # "Recorded" asks about the OT column, not calculated eligibility.
            _, summary = _read(group, rf"pay period total: ({_N}) hrs \(regular: ({_N})"
                                rf"(?: / ot: ({_N}))?(?: / pto: ({_N}))?\)")
            hours, base, ot, time_off = (_amount(v or "0") for v in summary.groups())
            _require(hours==base+ot+time_off)
            overtime.append(ot)
    sick, vacation = leave.values()
    facts = (f"period={start}/{end}", f"employees={len(seen)}", f"shifts={worked}",
             f"sick_users={len(sick)}", f"vacation_users={len(vacation)}")
    if regular or extra:
        _require(any(overtime))
        return _fact(i, "reported_hours", *facts, f"reported_ot={list(map(str,overtime))}")
    if attendance:
        _require(attendance[1] in days and unexcused)
        return _fact(i, "absence_weekday", *facts, f"days={unexcused}", truth=attendance[1] in unexcused)
    if late:
        _require(late_count and unexcused)
        return _fact(i, "attendance_events", *facts, f"late={late_count}", f"absent={len(unexcused)}")
    if users:
        _require(users[1]!=users[3])
        first, second = (len(sick),len(vacation)) if users[1]=="sick leave" else (len(vacation),len(sick))
        return _fact(i, "leave_users", *facts, truth=first>second if users[2]=="more" else first<second)
    if consecutive:
        offsets = [sorted(t) for t in leave[consecutive[1]].values()]
        return _fact(i, "consecutive_leave", *facts, f"offsets={offsets}",
                     truth=any(a+1==b for t in offsets for a,b in zip(t,t[1:])))
    if coded:
        _require(sick and vacation and unexcused)
    if pto:
        _require(sick or vacation)
    return _fact(i, "daily_columns", *facts, "time=clock+hours+break", "paid_leave=hours+code")


def _sorting(q, rows):
    # Use independent fields, not the printed quantity when tally glyphs differ.
    claim = _assertion(q)
    worker = _clause(claim, r"tally sheet (?:records|shows|lists)", r"(?:the )?worker id"
                     r"(?: or employee identification number)?", r"of the (?:fur )?trimmer",
                     r"who (?:performed the sorting|sorted the lot)")
    completed = _clause(claim, r"sorting was (?:completed|finished)", r"in (?:a single|one) (?:work )?shift",
                        r"on (?:one|a single) (?:date|day)(?: \(not spread over multiple dates\))?")
    if worker or completed:
        i, person = _read(rows, rf"worker: ([a-z]\. [a-z'-]+) #[0-9]+ date: ({_DATE})")
        j, times = _read(rows, rf"shift: [a-z]+ \({_CLOCK} - {_CLOCK}\) time completed: {_CLOCK}")
        _, signed = _read(rows, r"signature: ([a-z]\. [a-z'-]+)")
        a,b,c = (_clock(*times.groups()[p:p+3]) for p in (0,3,6))
        _require(i+1==j and person[1]==signed[1] and a<c<=b)
        _require(sum(s.startswith("shift:") for _,s in rows)==1)
        return _fact(j, "sorting_shift", f"date={_day(person[2])}", f"worker_line={i}",
                     f"shift_min={a}-{b}", f"completed_min={c}", "signature=matched")
    codes = _clause(claim, r"(?:specific )?pantone (?:color |colour )?codes"
                    r"(?: or (?:industry standard|standard) color reference numbers)?", rf"are (?:cited|{_RECORD})",
                    r"for at least one color (?:category|group)(?: on the tally sheet)?")
    categories = _clause(claim, rf"(at least|more than) ({_Q})",
                         r"(?:distinct|different) color (?:categories|groups)",
                         r"are (?:represented|present) in the sorted lot")
    mismatch = _clause(claim, r"a (?:discrepancy|difference) between",
                       r"(?:the )?(?:shipping documentation|packing slip) count",
                       r"and (?:the )?(?:actual received quantity|quantity received)")
    short = _clause(claim, r"is there an explicit (?:note|statement) that",
                    r"(?:one|a) (?:color/shade|color) category",
                    r"was (?:shorted|missing)(?: \(missing\))?", r"relative to",
                    r"(?:what was supposed to arrive|the expected shipment)")
    if codes or categories or mismatch or short:
        table = _between(rows, "---color/shade groups---", rf"total pieces sorted: {_N}")
        hues = {}
        for j,(n,s) in enumerate(table):
            hue = re.fullmatch(r"([a-z -]+) \((?:target: )?pantone ([0-9]{2}-[0-9]{4})(?: range)?\):",s)
            if hue:
                _require(hue[1] not in hues and hue[2] not in hues.values())
                _require(re.fullmatch(r"premium grade \.+ [i ]+ \([1-9][0-9]* pcs\)", table[j+1][1]))
                hues[hue[1]]=hue[2]
        _require(hues)
        if codes or categories:
            _require(not categories or _relation(categories[1],len(hues),_amount(categories[2])))
            return _fact(table[0][0], "named_colors", f"distinct_codes={len(hues)}")
        i,m = _read(rows, r"([a-z -]+) count (lower|higher) than packing slip indicated "
                    r"\(listed ([0-9]+), actual ([0-9]+)\)\.")
        diff = int(m[4])-int(m[3])
        _require(i>table[-1][0] and m[1] in hues and diff and (diff<0)==(m[2]=="lower"))
        if short:
            _require(diff<0)
        return _fact(i, "shipping_difference", f"listed={m[3]}", f"actual={m[4]}", f"delta={diff}")
    salvage = _clause(claim, r"is there a (?:category|group) of",
                      r"off-(?:specification|spec) materials", r"(?:flagged|identified) as",
                      r"(?:potentially )?salvageable", r"pending a (?:handling )?decision")
    discard = (_clause(claim, r"are any pieces from this lot", r"(?:designated|marked) for disposal"
                       r"(?: rather than salvage or production use)?")
               or _clause(claim, r"were any pieces (?:classified|described) as",
                          r"(?:completely )?unusable for production(?: purposes)?"))
    scrap = _clause(claim, rf"were ({_CMP}) ({_Q}) pieces", r"(?:designated|classified) as unsuitable",
                    r"for (?:any|all) production use", r"(?:due to|because of) quality defects")
    if salvage or discard or scrap:
        part = _between(rows, "off-spec/mixed shades:", rf"total pieces sorted: {_N}")
        _require(len(part)==2)
        i,a = _read(part,r"salvageable \.+ [i ]+ \(([1-9][0-9]*) pcs\)")
        j,b = _read(part,r"scrap bin \.+ ([i ]+) \(([1-9][0-9]*) pcs\)")
        notes = _between(rows, "off-spec mixed:", "premium grade: .+")
        _, saved = _read(notes,r"- ([1-9][0-9]*) salvageable show [a-z /]+ - hold for customer approval")
        k, waste = _read(notes,r"- ([1-9][0-9]*) scrap show [a-z +]+, discard per qc protocol")
        _require(a[1]==saved[1] and int(b[2])==int(waste[1])==b[1].count("i"))
        if scrap:
            _require(sum("discard" in s for _,s in rows)==1)
            return _compare("discard_count",f"{j},{k}",int(b[2]),scrap[1],_amount(scrap[2]),"pieces")
        return _fact(i, "disposition", f"hold={saved[1]}", f"discard={waste[1]}", f"note_line={k}")

def propose(question, choices, materials, kind):
    if (kind not in ("choice","noul","score") or not isinstance(question,str) or len(question)>700
            or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26
            or not isinstance(materials,(tuple,list)) or len(materials)!=1
            or not isinstance(materials[0],dict)):
        return
    body = materials[0].get("本文")
    if not isinstance(body,str) or not 0<len(body)<=100000:
        return
    labels, opts = [], []
    for c in choices:
        if not isinstance(c,str) or len(c)>4000:
            return
        name, _, desc = c.partition(":")
        name, desc = _norm(name), _norm(desc)
        if not name or name in labels or not desc:
            return
        labels.append(name)
        opts.append((name,desc))
    if kind=="noul" and set(labels)!={"true","false"}:
        return
    if kind=="score" and not all(re.fullmatch("-?(?:0|[1-9][0-9]{0,4})", k) for k in labels):
        return
    q = _norm(question).removesuffix("?").removesuffix(".")
    if not re.search(r"(?im)^[ \t]*(?:account balances as of |revenue summary|labor allocation|pay period:|sorting tally sheet|category: )",body):
        return
    rows = [(n, line) for n, raw in enumerate(body.splitlines(),1)
            if (line:=_norm(raw)) and not re.fullmatch(r"[-=─]{3,}", line)]
    try:
        proposal = (_balance(q, rows, kind, opts) or _income(q, rows, kind, opts)
                    or ((_field_cost(q, rows) or _attendance(q, rows) or _sorting(q, rows)) if kind == "noul" else None))
    except (ValueError, KeyError, IndexError, ArithmeticError):
        return
    if not proposal:
        return
    value, rule, facts = proposal
    if kind=="noul":
        if type(value)!=bool:
            return
        value = labels.index(str(value).lower())
    if type(value)!=int or not 0<=value<len(labels):
        return
    digest = sha256(json.dumps([kind,question,sorted(choices),body], ensure_ascii=False).encode()).hexdigest()
    return Evidence(value, "evalsafe.metrics."+rule, facts+("input_sha256="+digest,))
