"""Read explicit work orders and receiving labels as closed document tasks.

Only what the record states can be compared to a rubric. A test result
cannot establish operating permission, a deadline or equipment safety.
The caller supplies the complete set of labels and descriptions.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
import re

from .records import _Q, _DATE, _day, _one, _norm

_DEC = r"[0-9]{1,8}(?:\.[0-9]{1,3})?"
_ID = r"[a-z0-9]+(?:-[a-z0-9]+)*"


# These rules establish whether a type of information is documented.
# A separate numeric requirement or a negated statement needs a different proof.
_CONFLICT = re.compile(
    r"\d|\b(?:not|never|cannot|missing|lacks?|insufficient|unclear|absent|ambiguous|"
    r"denied|prohibited|forbidden|withdrawn|revoked|suspended|unauthorized|"
    r"unless|except|pending|temporary|limited|conditional|incomplete|unverified)\b"
    r"|n['’]t\b"
)
_STOP = re.compile(
    r"\b(?:withdrawn|rescinded|denied|suspended|unauthorized|retracted|void|invalidated|"
    r"not|never|cannot|prohibited|forbidden|withheld|blocked|hold|shutdown|stop|"
    r"out of service|no authorization|no approval|no permission|no operation|no closure)\b"
    r"|n['’]t\b"
)


def _pick(options, conditions, rule, *facts):
    """Every required facet must occur together in just one alternative."""
    hits = [i for i, text in enumerate(options)
            if all(re.search(pattern, text) for pattern in conditions)
            and not _CONFLICT.search(text)]
    if len(hits) == 1:
        return hits[0], "operations." + rule, facts


def _field(rows, key, pattern):
    i, item = _one(rows, r"^(?:" + key + r"): (.+)$")
    match = re.fullmatch(pattern, item[1])
    if not match:
        raise ValueError("unrecognized field")
    return i, match


def _maintenance(q, rows, labels, ds, kind):
    if not re.search(r"\b(?:cable|circuit|maintenance|test cycle)\b", q):
        return
    if any(re.search(r"\b(?:revoked|cancelled|pending|deferred|superseded|extended|reopened|"
                     r"failed|overdue|revised|retest required|exception granted)\b", line)
           for _, line in rows):
        return
    if kind == "choice" and any(_STOP.search(line) for _, line in rows):
        return
    if kind == "choice" and "operational restrictions" in q:
        n, _ = _field(rows, r"current operational status", "in service [-–] normal")
        j, _ = _one(rows, r"(?:^|\. )(?:cable|circuit) approved for continued operation without restrictions\.$")
        if (j == n+1 and not any(re.search(r"\b(?:with restrictions|conditional|restricted|"
                                          r"limited to|probationary|out of service)\b", s)
                                 for i, s in rows if i >= n)):
            hits = [i for i, (label, desc) in enumerate(zip(labels, ds))
                    if re.fullmatch(r"(?:full )?normal service\s*[-–,]?\s*(?:no restrictions|unrestricted)", label)
                    and re.search(r"\b(?:without limitations|unrestricted|no limitations)\b", desc)
                    and not _CONFLICT.search(desc)
                    and not re.search(r"\b(?:no authorization|no permission|no approval|with restrictions)\b", desc)]
            if len(hits) == 1:
                return hits[0], "operations.recorded_status", (f"status_line={n}", f"approval_line={j}",
                                                              "explicit=normal/unrestricted")
    if kind == "choice" and "work order" in q and "closed" in q and "handed off" in q:
        n, _ = _field(rows, "work order", _ID)
        j, tm = _field(rows, "completion time", r"((?:[01][0-9]|2[0-3]):[0-5][0-9])(?: hrs)?")
        k, _ = _field(rows, "supervisor notified", r"[a-z]\.? [a-z'-]{2,30}(?: \([a-z ]*supervisor\))?")
        if (n+1 == j == k-1 and not any(re.search(r"\b(?:in progress|incomplete|open issue|"
                                                   r"not notified|not complete|unresolved)\b", s)
                                        for _, s in rows)):
            combined = [a+" "+b for a,b in zip(labels, ds)]
            return _pick(combined, (r"^close now\b", r"completion \+ notification", r"work order",
                                    r"timestamp|date-time", r"supervisor"), "recorded_handoff",
                         f"order_line={n}", f"completed={tm[1]}", f"supervisor_line={k}")
    if kind == "score" and "next" in q and re.search(r"\b(?:calendar|scheduled)\b", q):
        i, test = _field(rows, "test date", _DATE)
        j, due = _field(rows, "next scheduled (?:maintenance|test)", _DATE)
        k, basis = _field(rows, "basis", r"(?:standard )?([1-9][0-9]?)[- ]month (?:testing |maintenance )?"
                          r"interval for ([1-9][0-9]* ?kv) [a-z ]+ per (?:maintenance schedule|policy) "
                          r"([a-z]+-[a-z0-9-]+)(?: and regulatory requirement [a-z0-9 -]+)?\.?")
        _, circuit = _field(rows, "circuit designation", r"([1-9][0-9]* ?kv) .+")
        start, end = _day(test[0]), _day(due[0])
        months = 12*(end.year-start.year) + end.month-start.month
        if (k != j+1 or i >= j or months != int(basis[1]) or start.day != end.day
                or circuit[1].replace(" ", "") != basis[2].replace(" ", "")):
            return
        conditions = (r"next (?:scheduled )?(?:maintenance|test) date", r"scheduling basis|interval policy")
        if "calendar" in q:
            conditions += (r"asset scope",)
        return _pick(ds, conditions, "maintenance_calendar", f"origin={start}", f"next={end}",
                     f"months={months}", f"basis_line={k}", f"scope={basis[2]}")


def _production(q, rows, labels):
    if not ("maintenance" in q and "schedule impact" in q and "quantif" in q):
        return
    i, m = _field(rows, "machine", r".+\(line ([0-9]+), station [0-9]+\)")
    j, _ = _one(rows, r"^production impact:$")
    k, loss = _one(rows, r"^machine down until [^.]+\. (?:estimated )?([0-9]+)-([0-9]+) hours downtime\. "
                       r"line ([0-9]+) running at ([0-9]+)% capacity\b")
    if (j+1 != k or m[1] != loss[3] or not 0 < int(loss[1]) <= int(loss[2])
            or not 0 < int(loss[4]) < 100 or sum("downtime" in s for _,s in rows) != 1):
        return
    return _pick(labels, (r"fully quantified", r"downtime", r"throughput"), "production_impact",
                 f"machine_line={i}", f"loss_line={k}", f"hours={loss[1]}..{loss[2]}",
                 f"capacity_reduction={100-int(loss[4])}%")


def _receiving(q, rows, labels, ds, kind):
    if kind == "choice" and "routing code" in q and "putaway" in q:
        n, code = _field(rows, "routing code", r"(?:dest|wh)-([a-z]{3})-([a-z][0-9]+)")
        m, _ = _field(rows, "ship to", r"[a-z ]+ (?:distribution center|warehouse)")
        j, zone = _one(rows, r"^([a-z]{3,}) warehouse [-–] section ([a-z][0-9]+)$")
        if (n+1 == m == j-1 and code[2] == zone[2] and zone[1].startswith(code[1])
                and sum("section " in s for _,s in rows) == 1):
            return _pick(labels, (r"putaway", r"warehouse zone", r"section", r"routing code"),
                         "warehouse_zone", f"code_line={n}", f"address_line={j}", f"section={zone[2]}",
                         "facility-prefix-assumption")
    if kind != "score":
        return
    if "bolt" in q and ("yardage" in q or "unit price" in q):
        n, amount = _one(rows, rf"^full bolt [-–] ({_DEC}) (yards?|meters?)$")
        qty, unit = Decimal(amount[1]), amount[2].removesuffix("s")
        if qty <= 0 or sum("full bolt" in s for _,s in rows) != 1:
            return
        if "yardage" in q and unit == "yard":
            return _pick(ds, (r"total yardage", r"stated clearly", r"directly compared"),
                         "yardage", f"quantity_line={n}", f"yards={qty}")
        if "total" in q:
            i, price = _field(rows, "retail price", r"\$([0-9]{1,7}\.[0-9]{2})/(yard|meter)")
            j, total = _field(rows, "bolt total", r"\$([0-9]{1,9}\.[0-9]{2})")
            if price[2] != unit or Decimal(price[1])*qty != Decimal(total[1]):
                return
            return _pick(ds, (r"quantity", r"unit basis", r"unit price", r"total", r"verify consistency"),
                         "reconciled_total", f"lines={n},{i},{j}", f"unit={unit}",
                         f"quantity={qty}", f"price={price[1]}", f"total={total[1]}")
    if "bolt" in q and "stacking" in q:
        if re.search(rf"\b{_Q}\b|\b(?:exceeds?|above|below|at least|at most|greater|fewer|more|less)\b", q):
            return
        # A numeric count in a rubric could disagree with the recorded limit.
        # Handle presence of a documented limit only.
        ds = ["" if re.search(rf"\b{_Q}\b", s) else s for s in ds]
        k, maximum = _one(rows, r"^[-•]? ?do not stack more than ([1-9][0-9]*) bolts high\.?$")
        if sum("stack" in s for _,s in rows) == 1:
            return _pick(ds, (r"explicit stacking", r"maximum number|maximum stack"),
                         "stack_limit", f"line={k}", f"max_count={maximum[1]}")
    if "fabric" in q and "fiber composition" in q:
        k, _ = _one(rows, r"^description:$")
        j, detail = _one(rows, r"^100% (cotton|linen|wool|polyester|silk|rayon)(?: [a-z-]+){0,2}$")
        if k+1 == j and sum("%" in s for _,s in rows) == 1:
            return _pick(ds, (r"specific fiber types", r"percentages", r"complete composition"),
                         "single_fiber", f"line={j}", f"fiber={detail[1]}", "share=100%")
    if "bolt" in q and "who" in q and "processed" in q and "when" in q:
        i, _ = _field(rows, "banded by|processed by", r"[a-z]\.? [a-z'-]{2,40}")
        j, d = _field(rows, "date", rf"{_DATE}|[0-9]{{1,2}}/[0-9]{{1,2}}/[0-9]{{2}}")
        k, shift = _field(rows, "shift", r"day|night|evening|morning|first|second|third")
        short = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/([0-9]{2})", d[0])
        if short:
            # Do not choose a century or day/month order from the machine clock.
            _, made = _field(rows, "production date", _DATE)
            production = _day(made[0])
            m, day, year = map(int, short.groups())
            if (year != production.year % 100 or day <= 12 or
                    date(production.year, m, day) < production):
                return
            when = f"short_date={d[0]}/production-year-assumption"
        else:
            when = f"date={_day(d[0])}"
        if i+1 == j == k-1:
            return _pick(ds, (r"worker id", r"date", r"shift", r"all present"),
                         "processing_event", f"worker_line={i}", when, f"shift={shift[0]}")


def resolve(q, labels, descriptions, body, kind):
    if (len(q) > 768 or len(body) > 100000 or len(labels) > 512 or
            re.search(r"\b(?:except|incorrect|ignore|disregard|not|least likely|false|contradictory)\b", q)):
        return
    rows = [(i, _norm(s)) for i, s in enumerate(body.splitlines(), 1)]
    try:
        result = _maintenance(q, rows, labels, descriptions, kind)
        if not result and kind == "choice":
            result = _production(q, rows, labels)
        return result or _receiving(q, rows, labels, descriptions, kind)
    except (ValueError, ArithmeticError):
        return
