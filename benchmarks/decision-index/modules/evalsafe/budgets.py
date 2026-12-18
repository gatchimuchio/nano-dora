# SPDX-License-Identifier: Apache-2.0
"""Compare quantities from dated plans and expenditure records.

A line-item estimate need not be the budget authorization. Prior-quarter
variance, current allocations, annualized pace and a revised year-end
forecast are separate observations. Only use a total after reconciliation
of the components used to compute it.
"""
from __future__ import annotations

from calendar import monthrange
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from .forms import _fact, _read
from .metrics import _assertion, _between, _clause, _match, _require, _select
from .records import _CMP, _DATE, _N, _Q, _amount, _compare, _day, _norm, _one, _relation

_USD = rf"\$({_N})"
_DELTA = rf"([+-]){_USD}"
_NAME = r"[a-z][a-z &/-]*"


def _signed(sign, amount):
    return _amount(amount) * (-1 if sign == "-" else 1)


def _blocks(rows, head):
    """Yield each matching heading and its non-overlapping detail rows."""
    starts = [(i, n, m) for i, (n, s) in enumerate(rows) if (m := re.fullmatch(head, s))]
    _require(starts)
    for k, (i, n, m) in enumerate(starts):
        stop = starts[k+1][0] if k+1 < len(starts) else len(rows)
        yield n, m, rows[i+1:stop]


def _forecast(q, rows, kind, options):
    i, p = _read(rows, rf"forecast period: ({_DATE}) - ({_DATE})")
    start, end = map(_day, p.groups())
    _require(start <= end and start.day == 1 and end.day == monthrange(end.year, end.month)[1])
    months = (end.year-start.year)*12 + end.month-start.month + 1
    for _, s in rows:
        header = re.fullmatch(r"project id project name q([1-4]) forecast % of total", s)
        if header:
            _require(months == 3 and start.month == 3*int(header[1])-2)
    if kind == "noul" and (m := _clause(
            q, r"(?:the )?forecast (?:covers|spans)", rf"({_CMP}) ({_Q}) months?",
            r"(?:within|in) (?:a single|one) quarter")):
        _require(start.year == end.year and (start.month-1)//3 == (end.month-1)//3)
        return _compare("calendar_months", i, months, m[1], _amount(m[2]), "months")

    j, head = _read(rows, r"project id project name q([1-4]) forecast % of total")
    quarter = int(head[1])
    _require(months == 3 and start.month == 3*quarter-2)
    prior = quarter-1 or 4
    boundary = (r"division operations(?: & administration)?"
                if any(s.startswith("division operations") for _, s in rows)
                else r"forecast assumptions(?: & notes)?")
    stop, _ = _read(rows, boundary)
    section = [(n, s) for n, s in rows if j < n < stop]
    projects = list(_blocks(section, r"project: ([\w-]+) \| ([^|]+)"))
    ids = {h[1] for _, h, _ in projects}
    _require(len(ids) == len(projects) == sum(s.startswith("project:") for _, s in rows))
    summary = [(n, s) for n, s in section if n < projects[0][0]]
    _require(not any(re.search(r"\b(?:omitted|inactive|cancelled|superseded|withdrawn|retracted)\b", s)
                     for _, s in section))
    # Check coverage by project identifier. A divisional cost center is
    # accounted for separately and does not have a project variance note.
    centers = {s.split(": ", 1)[1] for _, s in rows if s.startswith("cost center: ")}
    listed = [s.split()[0] for _, s in summary if "$" in s and not s.startswith("total ")]
    _require(len(listed) == len(set(listed)) and set(listed) == ids | centers and not ids & centers)
    for ident in ids:
        _read(summary, rf"{re.escape(ident)} .+ {_USD} {_N}%")
    if kind == "noul":
        if _clause(q, r"(?:are )?(?:billing|hourly|labor) rates", r"(?:shown as )?(?:different|distinct)",
                   r"across (?:roles|labor categories)(?:, rather than using (?:a|one) uniform rate for all labor categories)?"):
            # A witness for distinct rates needs two correctly extended lines
            # in one project. It makes no claim about other projects' totals.
            for n, _, part in projects:
                personnel = _between(part, rf"personnel costs {_USD}", rf"equipment (?:&|and) instrumentation {_USD}")
                rates = {}
                for _, text in personnel:
                    m = _match(rf"- ({_NAME}) \((?:(\d+) @ )?({_N}) hrs @ {_USD}/hr\) {_USD}", text)
                    count, hours, rate = int(m[2] or "1"), _amount(m[3]), _amount(m[4])
                    _require(count*hours*rate == _amount(m[5]) > 0 and m[1] not in rates)
                    rates[m[1]] = rate
                _, total = _read(part, rf"personnel costs {_USD}")
                _require(sum(_amount(s.rsplit("$", 1)[1]) for _, s in personnel) == _amount(total[1]))
                if len(set(rates.values())) > 1:
                    return _fact(n, "role_rates", f"role_count={len(rates)}", f"min_rate={min(rates.values())}",
                                 f"max_rate={max(rates.values())}", f"labor_total={total[1]}")
        if _clause(q, r"(?:the )?forecast (?:shows|includes) monthly phasing",
                   r"(?:\(month 1/month 2/month 3\) )?rather than (?:only )?a quarter(?:ly)? total for each project"):
            _require(not any(re.search(r"monthly (?:cost|budget|phasing|allocat|expenditure)|month [123]|"
                                       r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* *(?::|\$)", s)
                             or s.count("$") > 2 and "variance" not in s for _, s in rows))
            for _, _, part in projects:
                _read(part, rf"project total {_USD}")
            return _fact(j, "period_column", f"single_amount_column=Q{quarter}", f"projects={len(ids)}", truth=False)
    if (kind == "choice" and re.search(r"contingency reserv", q) and re.search("structur|allocat", q)
            and re.search(r"approach|structure|method", q) and "risk" in q):
        reserves = [_read(part, rf"contingency reserve \(({_N})%\) {_USD}") for _, _, part in projects]
        rates, values = zip(*[(_amount(m[1]), _amount(m[2])) for _, m in reserves])
        _, band = _read(rows, rf"contingency reserves: allocated at ({_N})-({_N})% of project direct costs based on risk")
        _require(_amount(band[1]) <= min(rates) < max(rates) <= _amount(band[2]) and len(set(values)) > 1)
        return _select(options, ("distinct|different", "contingency", "projects", "risk"),
                       "reserve_structure", f"project_count={len(ids)}", f"rates={rates}", f"reserves={values}")

    # Validate each signed dollar variance for the immediately preceding
    # quarter. Do not substitute the new forecast for last quarter's plan.
    if not (re.search(r"(prior|previous) quarter", q) and "variance" in q):
        return
    changes, lines, reasons = [], [], []
    for _, _, part in projects:
        line, note = _read(part, rf"variance note q{prior}: (.+)")
        _require(sum(s.startswith("variance note") for _, s in part) == 1)
        text = " ".join([note[1]] + [s for k, s in part if k > line])
        note_rows = [(line, text)]
        _require(not re.search(r"revised|superseded|cancelled|corrected|not due to|uncertain", text))
        _, forecast = _one(note_rows, rf"\bforecast (?:of )?{_USD}")
        _, actual = _one(note_rows, rf"\b(?:actual(?: q{prior})?(?: expenditure)?|q{prior} expenditure) (?:of |was )?{_USD}")
        _, stated = _one(note_rows, rf"\({_DELTA}\)")
        delta = _amount(actual[1])-_amount(forecast[1])
        _require(delta == _signed(*stated.groups()))
        changes.append(delta)
        lines.append(line)
        reasons.append(bool(re.search(r"\b(?:due to|as)\b.*(?:delay|repair|approval|modification|contamination|scope)", text)))
    facts = (f"prior=Q{prior}", f"note_lines={lines}", f"actual_minus_forecast={changes}")
    if kind == "noul" and _clause(
            q, r"does (?:the )?(?:variance section|forecast|report) (?:quantify|state|show)",
            r"(?:the )?(?:prior|previous) quarter variance", r"in dollars for (?:each|every) project"
            r"(?: and not only provide narrative explanations)?"):
        return _fact(j, "project_deltas", *facts)
    if (kind == "choice" and re.search(r"caus(?:e|al)|attribution", q)
            and re.search(r"technical|operational", q) and all(reasons)):
        return _select(options, ("variances?", "explained", "specific", "technical|operational"),
                       "variance_causes", *facts, f"attributions={len(reasons)}")


def _dashboard(q, rows):
    claim = _assertion(q)
    if _clause(claim, r"budget variance using both", r"planned (?:spend|expenditures) and actual (?:spend|expenditures)"
               r"(?: \(not just a single total\))?") or _clause(
            claim, r"(?:document|report) (?:quantify|show) budget variance",
            r"using both planned (?:spend|expenditures) and actual (?:spend|expenditures)(?: \(not just a single total\))?"):
        i, a = _read(rows, rf"ytd actual expenditure: {_USD}")
        j, b = _read(rows, rf"ytd planned expenditure: {_USD}")
        k, d = _read(rows, rf"variance: {_DELTA} \(([+-])({_N})%\)")
        planned, actual = _amount(b[1]), _amount(a[1])
        _require(planned > 0 and actual-planned == _signed(d[1], d[2]))
        _require(abs(100*(actual-planned)/planned-_signed(d[3], d[4])) <= Decimal(".05"))
        return _fact(k, "ytd_delta", f"actual={actual}@{i}", f"planned={planned}@{j}", f"variance={actual-planned}")
    percent = _clause(claim, r"([a-z]+) cost variance", rf"({_CMP}) ({_Q})(?:%| percent)",
                      r"of (?:the )?budget(?:ed amount)?")
    spent = re.fullmatch(rf"([a-z]+) costs (?:are )?(?:tracking )?({_CMP}) "
                         r"(?:the )?planned budget(?: allocation)?(?: for the reporting period)?", claim)
    if percent or spent:
        query = percent or spent
        part = _between(rows, "breakdown by category:", r"contingency reserve remaining: .+")
        i, category = _read(part, rf"{query[1]}(?: & [a-z ]+)?: {_USD} \(planned: {_USD}\) {_DELTA}")
        actual, planned = map(_amount, category.group(1, 2))
        delta = actual-planned
        _require(planned > 0 and delta == _signed(category[3], category[4]))
        if percent:
            _require(delta >= 0)
            return _compare("cost_variance_pct", i, 100*delta/planned, query[2], _amount(query[3]), "percent")
        return _compare("category_actual", i, actual, query[2], planned, "USD")
    if _clause(claim, r"(?:are )?(?:the )?route optimization opportunities",
               r"(?:identified in (?:the )?technical analysis )?quantified in terms of",
               r"(?:potential )?cost savings(?: or (?:delivery|travel) time reduction)?"):
        i, _ = _read(rows, "technical analysis - route optimization:")
        j, savings = _read(rows, rf"- projected annual savings: {_USD}(k?) in transportation costs, .+")
        _require(i < j <= i+5)
        value = _amount(savings[1])*(1000 if savings[2] else 1)
        return _fact(j, "route_savings", f"projected_annual_usd={value}", truth=value>0)
    if _clause(claim, r"do fuel pric(?:e|ing) projections", r"(?:incorporated in the transportation cost analysis )?indicate",
               r"(increasing|decreasing) pressure on carrier (?:operations|operating) costs"):
        i, _ = _read(rows, "transportation cost projections:")
        j, price = _read(rows, rf"- (?:diesel )?fuel averaging {_USD}/gallon \([a-z]+ avg\), (up|down) from {_USD} q[1-4] forecast")
        k, extra = _read(rows, rf"- projecting q[1-4] fuel surcharge impact of additional {_USD}k-{_USD}k")
        _require(i < j < k <= i+4 and 0 < _amount(extra[1]) <= _amount(extra[2]))
        _require(price[2] == "up" and _amount(price[1]) > _amount(price[3]))
        return _fact(j, "fuel_pressure", f"price={price[1]}", f"baseline={price[3]}",
                     f"additional_kusd={extra[1]}..{extra[2]}", truth="increasing" in claim)


def _tracker(q, rows):
    """Reconcile each extension and signed estimate variance before aggregation."""
    claim = _assertion(q)
    spread = _clause(claim, r"(?:most expensive|highest priced) (?:single )?line item costs?",
                     rf"({_CMP}) ({_Q}) times", r"(?:the )?(?:least expensive|cheapest) (?:line )?item")
    over = _clause(claim, r"(?:budget analysis (?:reveal|show) )?any category where",
                   r"(?:every|each) (?:single )?item (exceeded|was below) (?:its )?estimated cost")
    chairs = _clause(claim, r"dining (?:room )?chairs are (?:represented|recorded) as",
                     r"multiple separate line items(?: rather than a single aggregated chairs total)?")
    count = _clause(claim, r"are there (more|fewer) seating pieces (?:itemized|listed)",
                    r"for (?:the )?(living|dining) area than for (?:the )?(living|dining) area")
    order = _clause(claim, r"is there (?:any|an) item that is client-approved",
                    r"but (?:explicitly )?not yet (?:ordered|placed/ordered)")
    statuses = _clause(claim, r"tracking system identifies which orders have been placed",
                       r"(?:with vendors )?(?:versus|vs\.) which are (?:still )?pending placement")
    columns = _clause(claim, r"(?:spreadsheet includes )?separate (?:columns|fields)(?: \(or equivalent fields\))? for",
                      r"estimated cost, actual cost, and variance", r"for (?:individual|each) line items?")
    summary_variance = _clause(claim, r"(?:at least one|a) category[- ]level total",
                               r"(?:\(not just line items\) )?includes (?:a )?(?:budget )?variance summary",
                               r"comparing estimated (?:versus|and) actual (?:spend|costs?)")
    balance = _clause(claim, r"(?:spreadsheet indicates )?(?:a )?net remaining budget (surplus|deficit)",
                      r"after summing (?:actual/committed|committed|actual) costs against the total budget")
    savings = _clause(claim, r"budget variance for (?:the )?living and dining areas combined",
                      r"shows (?:a )?net (savings|overrun) against (?:the )?original estimated total")
    pending = _clause(claim, r"(?:total )?remaining balance is sufficient to cover all items",
                      r"(?:currently )?awaiting client approval at (?:their )?estimated costs")
    share = _clause(claim, r"([a-z]+) furniture purchases account for", rf"({_CMP}) ({_Q})(?:%| percent)",
                    r"of total actual expenditures(?: to date)?")
    if not any((spread, over, chairs, count, order, statuses, columns, balance,
                savings, pending, share, summary_variance)):
        return
    summary, heading = _read(rows, r"budget summary(?: - (.+))?")
    body = [(n, s) for n, s in rows if n < summary]
    _require(not any(re.search(r"^(?:item|status): .*\b(?:cancelled|withdrawn|void|superseded)\b", s)
                     for _, s in body))
    categories = {}
    item_names = set()
    lines = []
    estimates = []
    quantities = {}
    waiting = []
    placed, unplaced = [], []
    for n, category, section in _blocks(body, r"category: (.+)"):
        name = category[1]
        _require(name not in categories)
        label = name.partition(" - ")[0]
        end, subtotal = _read(section, rf"{re.escape(label)} subtotal: {_USD}")
        extended, quantities[name] = [], 0
        for j, item, detail in _blocks(section, r"item: (.+)"):
            _require(j < end and item[1] not in item_names)
            _require(not any(k > end and t.startswith(("line total:", "unit cost:", "budget est.:", "quantity:"))
                             for k, t in detail))
            item_names.add(item[1])
            _, unit = _read(detail, rf"unit cost: {_USD}(?: \([a-z]+ {_USD} \+ [a-z]+ {_USD}\))?")
            if unit[2]:
                _require(_amount(unit[1]) == _amount(unit[2])+_amount(unit[3]))
            _, qty = _read(detail, r"quantity: ([1-9]\d{0,4})(?: set)?")
            _, actual = _read(detail, rf"line total: {_USD}")
            _, budget = _read(detail, rf"budget est\.: {_USD} \| variance: {_DELTA}(?: [✓⚠])?")
            cost = _amount(actual[1])
            estimate = _amount(budget[1])
            _require(cost == int(qty[1])*_amount(unit[1]) > 0 and estimate > 0)
            _require(cost-estimate == _signed(budget[2], budget[3]))
            quantities[name] += int(qty[1])
            extended.append((cost, estimate))
            lines.append(cost)
            estimates.append(estimate)
            if order or statuses or pending:
                row, status = _read(detail, r"status: (.+)")
                _require(re.match(r"^(?:client approved|approved|pending)(?: |$)", status[1]))
                if status[1].startswith("pending"):
                    _require("client" in status[1])
                    waiting.append(estimate)
                if re.fullmatch(r"(?:client )?approved - (?:order placed|ordered) [\d/]+", status[1]):
                    placed.append(row)
                if re.fullmatch(r"(?:client )?approved - order pending (?:client )?signature(?: on po)?", status[1]):
                    unplaced.append(row)
        _require(sum(v for v, _ in extended) == _amount(subtotal[1]))
        categories[name] = extended
    _require(len(lines) == sum(s.startswith("line total:") for _, s in body)
             == sum(s.startswith("item:") for _, s in rows))
    facts = (f"categories={len(categories)}", f"items={len(lines)}",
             f"line_costs={sum(lines)}", f"line_estimates={sum(estimates)}")
    if spread:
        return _fact(summary, "cost_extremes", *facts, f"max={max(lines)}", f"min={min(lines)}",
                     f"multiplier={_amount(spread[2])}",
                     truth=_relation(spread[1], max(lines), min(lines)*_amount(spread[2])))
    if over:
        op = "above" if over[1] == "exceeded" else "below"
        matches = sum(all(_relation(op, v, e) for v, e in pairs) for pairs in categories.values())
        return _fact(summary, "uniform_variance", *facts, f"uniform_{op}={matches}", truth=matches>0)
    if chairs or count:
        dining = categories["dining chairs"]
        if chairs:
            _require(quantities["dining chairs"] > 1)
            return _fact(summary, "chair_lines", *facts, f"quantity={quantities['dining chairs']}",
                         f"lines={len(dining)}", truth=len(dining)>1)
        _require(count[2] != count[3])
        areas = {"living": quantities["seating - living room"], "dining": quantities["dining chairs"]}
        return _fact(summary, "seating_quantity", *facts, f"quantities={areas}",
                     truth=_relation("above" if count[1] == "more" else "below", areas[count[2]], areas[count[3]]))
    if order or statuses:
        _require(unplaced and (not statuses or placed))
        return _fact(summary, "order_state", f"approved_pending_lines={unplaced}", f"placed_lines={placed}")
    if columns:
        return _fact(summary, "line_variances", *facts, "unit*qty=cost; cost-estimate=variance")
    part = [(n, s) for n, s in rows if n > summary]
    for name, entries in categories.items():
        _, listed = _read(part, rf"{re.escape(name)} {_USD}")
        _require(_amount(listed[1]) == sum(v for v, _ in entries))
    _, total = _read(part, rf"total project costs: {_USD}")
    _, current = _read(part, rf"current total: {_USD}")
    _, original = _read(part, rf"original budget allocation: {_USD}")
    _, rest = _read(part, rf"remaining budget: (-?){_USD}")
    actual, approved = sum(lines), _amount(original[1])
    _require(actual == _amount(total[1]) == _amount(current[1]))
    _require(approved-actual == _signed(rest[1] or "+", rest[2]))
    facts += (f"approved={approved}", f"balance={approved-actual}")
    if summary_variance:
        # Every category has exactly one subtotal and one amount-only
        # summary row. Require the entire summary table to be accounted for.
        table = [(n, s) for n, s in _between(rows, r"budget summary(?: - .+)?", rf"total project costs: {_USD}")
                 if not re.fullmatch(r"_+", s)]
        _require(len(table) == len(categories))
        _require(sum("subtotal:" in s for _, s in body) == len(categories))
        _require(sum("variance" in s for _, s in body) == len(lines))
        _require(not any("variance" in s and "category" in s for _, s in part))
        return _fact(summary, "subtotal_fields", *facts, "category_amount_columns=1", truth=False)
    if savings:
        _require(heading[1] and re.search(r"living (?:&|and) dining areas", heading[1]))
        return _fact(summary, "estimated_vs_actual", *facts,
                     truth=_relation("below" if savings[1] == "savings" else "above", actual, sum(estimates)))
    if balance:
        return _fact(summary, "budget_remaining", *facts, truth=(approved>actual if balance[1]=="surplus" else approved<actual))
    if share:
        selected = [pairs for name, pairs in categories.items() if name.split()[0] == share[1]]
        _require(len(selected) == 1)
        amount = sum(v for v, _ in selected[0])
        return _fact(summary, "cost_share", *facts, f"category={share[1]}", f"subtotal={amount}",
                     f"threshold_pct={share[3]}", truth=_relation(share[2], 100*amount, actual*_amount(share[3])))
    if pending:
        _, listed = _read(part, r"items pending client approval: (\d+)")
        # A single pending line more expensive than the entire balance
        # disproves coverage even when the status summary count conflicts.
        _require(waiting and (len(waiting) == int(listed[1]) or max(waiting) > approved-actual))
        return _fact(summary, "pending_cover", *facts, f"pending_max={max(waiting)}",
                     f"pending_sum={sum(waiting)}", f"pending_count={len(waiting)}", f"reported_count={listed[1]}",
                     truth=approved-actual >= sum(waiting))


def _training(q, rows):
    claim = _assertion(q)
    unit = _clause(claim, r"([a-z]+) training category is described as (cost-efficient|cost-inefficient)",
                   r"on a per-participant basis", r"relative to (?:its |the )?budgeted unit cost")
    timing = (_clause(claim, r"at (?:the )?(?:fiscal-year )?halfway point,",
                      r"(?:aggregate|total) training spend(?:ing)? is tracking",
                      r"(above|below) (?:the )?(?:approved )?annual budget")
              or _clause(claim, r"(?:report states that, in aggregate, )?(?:total )?training spend(?:ing)?",
                         r"at mid-year is (above|below)", r"(?:the )?(?:approved )?annual budget when annualized"))
    redistribute = _clause(claim, r"are budget reallocation requests",
                           r"(?:among|included in) (?:the )?(?:proposed )?corrective actions")
    enroll = _clause(claim, r"(?:report present )?(?:at least one|a) corrective action that",
                     r"(?:explicitly )?(?:caps|limits)(?: or throttles)? enrollment(?: to manage spend)?")
    worst = _clause(claim, r"enrollment controls are (?:proposed|recommended)(?: specifically)? for",
                    r"(?:the )?category with (?:the )?largest (unfavorable|favorable) variance")
    target = _clause(claim, r"([a-z]+) (?:certification |development )?programs are forecast",
                     r"to finish the year with (remaining funds|a shortfall)"
                     r"(?: \(an underspend\) rather than a shortfall)?")
    funding = _clause(claim, r"is there enough unspent budget in other categories",
                      r"to cover projected ([a-z]+) (?:development )?overruns",
                      r"through reallocation alone")
    if not any((unit, timing, redistribute, enroll, worst, target, funding)):
        return
    i, summary = _one(rows, rf"approved annual training budget of {_USD}\. total actual spending through q2 is {_USD}, "
                      rf"representing ({_N})% of the annual budget with six months remaining")
    annual, actual, ratio = map(_amount, summary.groups())
    section = _between(rows, "budget variance by training category", r"remaining budget availability(?: \(.+\))?")
    costs = {}
    details = {}
    for n, m, part in _blocks(section, rf"(\d+)\. ({_NAME})"):
        name = m[2]
        _require(int(m[1]) == len(costs)+1 and name not in costs)
        _, a = _read(part, rf"annual budget allocation: {_USD}")
        _, p = _read(part, rf"q1-q2 projected: {_USD}(?: \(.+\))?")
        _, b = _read(part, rf"q1-q2 actual: {_USD}")
        _, d = _read(part, rf"variance: {_DELTA} \(({_N})% (under|over) budget\)")
        allocation, projected, used = map(_amount, (a[1], p[1], b[1]))
        _require(allocation >= projected > 0 and used-projected == _signed(d[1], d[2]))
        _require((used > projected) == (d[4] == "over") and
                 abs(abs(used-projected)*100/projected - _amount(d[3])) <= Decimal(".05"))
        costs[name] = allocation, used, projected
        details[name] = part
    _require(annual == sum(a for a, _, _ in costs.values()) and actual == sum(b for _, b, _ in costs.values()))
    _require(annual > 0 and abs(actual*100/annual-ratio) <= Decimal(".05"))
    _require(sum(s.startswith("annual budget allocation:") for _, s in section) == len(costs))
    facts = (f"categories={len(costs)}", f"annual={annual}", f"through_Q2={actual}")
    if unit:
        name, = [name for name in costs if name.startswith(unit[1] + " ") and "training" in name]
        j, people = _read(details[name], rf"participants: ({_N})(?: [a-z ]+)? vs\. ({_N}) projected(?: \(.+\))?")
        _, prices = _read(details[name], rf"cost per trainee: {_USD} actual vs\. {_USD} budgeted")
        _, used, projected = costs[name]
        n, base = map(_amount, people.groups())
        current, expected = map(_amount, prices.groups())
        _require(min(n, base)>0 and (used*base <= projected*n) == (current <= expected))
        # A qualitative comparison must agree independently in the reported
        # rates and the implied rates. Do not certify exact cents from it.
        _require(abs(used/n-current) < Decimal(".01") and abs(projected/base-expected) < Decimal(".01"))
        return _fact(j, "unit_direction", f"reported={current}/{expected}", f"actual={used}/{n}",
                     f"planned={projected}/{base}", truth=(current<=expected)==(unit[2]=="cost-efficient"))
    if timing:
        planned = sum(p for _, _, p in costs.values())
        op = timing[1]
        # Distinguish an annualized pace from the total already spent.
        if "annualized" not in q:
            _require(_relation(op, actual*2, annual) == _relation(op, actual, planned))
        return _fact(i, "midyear_pace", *facts, f"half_plan={planned}", f"annualized={actual*2}",
                     truth=_relation(op, actual*2, annual))
    actions = _between(rows, "corrective actions(?: & recommendations)?", "conclusion")
    if redistribute:
        n, change = _read(actions, rf"recommend transferring {_USD} from ({_NAME})(?: \([^)]+\))? to ({_NAME}) to cover .+")
        _require(change[2] in costs and change[3] in costs and change[2] != change[3])
        _require(0 < _amount(change[1]) <= costs[change[2]][0]-costs[change[2]][1])
        return _fact(n, "budget_transfer", f"amount={change[1]}", f"from={change[2]}", f"to={change[3]}")
    if enroll or worst:
        j, heading = _read(actions, r"\d+\. ([a-z]+) program capacity planning")
        n, cap = _read(actions, r"implement waitlist management [^.]+ to control enrollment at budgeted levels "
                       r"\((\d+) participants per cohort\)\..*")
        _require(n == j+1 and int(cap[1]) > 0)
        if enroll:
            return _fact(n, "enrollment_limit", f"cap={cap[1]}", f"program={heading[1]}")
        sign = 1 if worst[1]=="unfavorable" else -1
        deltas = {name: sign*(b-p) for name, (_, b, p) in costs.items()}
        largest = max(deltas.values())
        _require(largest>0)
        category, = [name for name, amount in deltas.items() if amount == largest]
        controlled, = [name for name in costs if name.startswith(heading[1] + " ")]
        return _fact(n, "control_scope", f"category={category}", f"delta={sign*largest}",
                     f"controlled={controlled}", truth=category==controlled)
    forecast = _between(rows, "revised year-end forecast", rf"revised total forecast: {_USD} .+")
    _, expected = _read(rows, rf"revised total forecast: {_USD} .+")
    forecasts = {}
    for n, line in forecast:
        if "$" not in line:
            continue
        m = _match(rf"({_NAME}): {_USD} \(({_N})% (under|over) annual budget\)(?: .*)?", line)
        words = set(re.findall("[a-z]+", m[1]))
        name, = [name for name in costs if words <= set(re.findall("[a-z]+", name))]
        _require(name not in forecasts)
        forecasts[name] = _amount(m[2])
        allocation = costs[name][0]
        difference = forecasts[name]-allocation
        _require((difference>0)==(m[4]=="over") and abs(abs(difference)*100/allocation-_amount(m[3])) <= Decimal(".05"))
    _require(forecasts.keys() == costs.keys() and sum(forecasts.values()) == _amount(expected[1]))
    name, = [name for name in costs if name.startswith((target or funding)[1] + " ")]
    if "certification" in claim:
        _require("certification" in name)
    if "development" in claim:
        _require("development" in name)
    excess = forecasts[name]-costs[name][0]
    facts += (f"category={name}", f"projected={forecasts[name]}", f"allocation={costs[name][0]}")
    if target:
        _require(excess!=0)
        return _fact(i, "year_end_direction", *facts, truth=(excess<0)==(target[2]=="remaining funds"))
    available = sum(max(0, costs[g][0]-forecasts[g]) for g in costs if g!=name)
    if 0 <= available < excess:
        return _fact(i, "reallocation_bound", *facts, f"other_projected_savings={available}",
                     f"shortfall={excess-available}", truth=False)


def propose(question, choices, materials, kind):
    if (kind not in ("noul", "choice") or not isinstance(question, str) or not 1 <= len(question) <= 500
            or not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26
            or not isinstance(materials, (tuple, list)) or len(materials) != 1 or not isinstance(materials[0], dict)):
        return
    body = materials[0].get("本文")
    if not isinstance(body, str) or not 0 < len(body) <= 100000:
        return
    fields = (("forecast period:", _forecast), ("budget summary", _tracker),
              ("budget variance analysis", _dashboard), ("budget variance by training category", _training))
    readers = [f for tag, f in fields if re.search(r"(?im)^[ \t]*"+tag, body)]
    if len(readers) != 1 or (kind == "choice" and readers[0] != _forecast):
        return
    opts, labels = [], []
    for option in choices:
        if not isinstance(option, str) or len(option)>4000:
            return
        name, _, text = option.partition(":")
        name, text = _norm(name), _norm(text)
        if not name or not text or name in labels:
            return
        labels.append(name)
        opts.append((name, text))
    if kind == "noul" and set(labels) != {"true", "false"}:
        return
    q = _norm(question).removesuffix("?").removesuffix(".")
    if kind == "choice" and re.search(r"\b(?:not|least|except|incorrect|never|false|without|ignore|opposite)\b|\d", q):
        return
    rows = [(n, s) for n, line in enumerate(body.splitlines(), 1)
            if (s := _norm(line)) and not re.fullmatch(r"[-=─═_]{3,}", s)]
    try:
        reader = readers[0]
        result = reader(q, rows, kind, opts) if reader == _forecast else reader(q, rows)
        if not result:
            return
        value, rule, facts = result
        if kind == "noul":
            _require(type(value) is bool)
            value = labels.index(str(value).lower())
        _require(type(value) is int and 0 <= value < len(labels))
    except (ValueError, KeyError, IndexError, ArithmeticError):
        return
    digest = sha256(json.dumps([kind, question, sorted(choices), body], ensure_ascii=False).encode()).hexdigest()
    return Evidence(value, "evalsafe.budgets."+rule, facts+("input_sha256="+digest,))
