"""Closed stock lists, material counts and supply request records.

A negative answer about presence requires a complete inventory or section.
A reported date or a quantity is never a recommendation about stock use.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
import re

from .forms import _read
from .records import _day, _norm, _one, _DATE, _CLOCK, _clock, _amount, _Q, _CMP, _compare

_RISK = re.compile(r"\b(?:retracted|superseded|disregard|unconfirmed|void|correction|"
                   r"withdrawn|invalid|incomplete|hypothetical|revised|redacted)\b")
_NEG = re.compile(r"\b(?:incorrect|least likely|except|never|without|cannot|not|ignore|"
                  r"no|none|neither|nothing|ruled out|unverified|unlikely|denied|disputed|"
                  r"unless|would you|could|assume|excluding|additionally|hypothetical)\b|n't\b")
_DOC = r"(?:the )?(?:record|sheet|inventory|document|requisition|report|note|form)"
_COUNT = r"(?:stock|inventory) (?:counts?|assessments?)"
_PERIOD = r"(?:during|in) (?:this|the|the current) (?:reporting )?(?:period|shift)"


def _check(condition):
    if not condition:
        raise ValueError


def _section(rows, start, stop):
    i, _ = _read(rows, start)
    j, _ = _read(rows, stop)
    _check(i < j)
    return [(n, line) for n, line in rows if i < n < j]


def _stock_count(q, raw, rows):
    # Preserve the column separators. A dash in the par column is unknown.
    i, _ = _read(rows, r"item on hand par notes?")
    j, restock = _read(rows, r"\**\s*(?:need )?restock from ([a-z-]+(?: cooler)?): ([a-z ,.-]+)")
    _check(i < j and not _NEG.search(restock[2])
           and not any(n != j and re.search(r"\b(?:retriev\w*|collect\w*|restock\w*|take from|fetch\w*)\b", text)
                       for n, text in rows))
    table = []
    for line in raw[i:j-1]:
        if not line.strip() or set(line.strip()) == {"-"}:
            continue
        cols = [_norm(s) for s in re.split(r"\s{2,}", line.strip())]
        _check(3 <= len(cols) <= 4 and re.fullmatch(r"[\w ()-]+", cols[0])
               and re.fullmatch(r"(?:\d{1,5}(?:/\d+)?(?: [a-z.]+)?|full|empty)", cols[1])
               and re.fullmatch(r"\d+|--", cols[2]))
        table.append(cols)
    _check(table and len({v[0] for v in table}) == len(table))
    facts = (f"rows={len(table)}", f"header={i}", f"list={j}")
    if re.fullmatch(r"(?:each|every) (?:listed )?(?:ingredient|item|product) has (?:both )?"
                    r"(?:a )?(?:current quantity|count) and (?:a )?par (?:value|level)"
                    r"(?: shown)? (?:on|in) the same (?:line|row|line or row)", q):
        items = [t for t in table if not re.search(r"\b(?:towels?|buckets?|sanitizer)\b", t[0])
                 or "ingredient" not in q]
        _check(items)
        gaps = sum(t[2] == "--" for t in items)
        return gaps == 0, "par_columns", facts + (f"missing={gaps}",)

    def restock_list():
        inventory = [re.sub(r" \([^)]+\)$", "", t[0]) for t in table]
        resolved = set()
        for s in restock[2].split(","):
            words = s.strip(". ").split()
            hits = [name for name in inventory if words and all(
                any(w.startswith(word) for w in name.split()) for word in words)]
            _check(len(hits) == 1 and hits[0] not in resolved)
            resolved.add(hits[0])
        return inventory, resolved

    if re.fullmatch(rf"{_DOC} (?:includes?|lists?) (?:action items? )?(?:directing|requiring) "
                    r"(?:retrieval|restocking) of (?:items|ingredients) from (?:the )?walk-in(?: cooler)?", q):
        _check(restock[1] in {"walk-in", "walk-in cooler"})
        _, resolved = restock_list()
        return True, "named_storage", facts + ("location=" + restock[1], f"resolved={len(resolved)}")
    if re.fullmatch(r"(?:the )?action items (?:explicitly )?(?:state|specify) where "
                    r"(?:the )?(?:items|ingredients) should be (?:retrieved|taken) from"
                    r"(?: \(e\.g\., a named storage area\))?"
                    r"(?: rather than just saying to [“\x22]get[”\x22] them)?", q):
        _check(restock[1] in {"walk-in", "walk-in cooler", "pantry", "freezer", "storeroom"})
        _, resolved = restock_list()
        return True, "named_storage", facts + ("location=" + restock[1], f"resolved={len(resolved)}")
    if m := re.fullmatch(rf"{_DOC} (?:specifies|states|says) that ([a-z -]+) needs to be "
                         r"(?:retrieved|taken) from (?:the )?walk-in(?: cooler)?", q):
        _check(restock[1] in {"walk-in", "walk-in cooler"})
        inventory, resolved = restock_list()
        _check(inventory.count(m[1]) == 1)
        return m[1] in resolved, "retrieval_membership", facts + (f"resolved={len(resolved)}",)
    _, stamp = _read(rows, r"date: (\d{1,2})/(\d{1,2})/(\d{2}|\d{4}) time: "
                     r"(\d{1,2}):(\d{2}) ?(am|pm) shift: [a-z]+")
    _check(int(stamp[2]) > 12 and 1 <= int(stamp[4]) <= 12 and int(stamp[5]) < 60)
    today = date(int(stamp[3]) + 2000 * (len(stamp[3]) == 2), int(stamp[1]), int(stamp[2]))
    if re.fullmatch(rf"(?:the )?{_COUNT} (?:includes?|shows?) (?:a )?(?:time marker|clock time)"
                    r"(?: \(clock time or .mid-shift. equivalent\))?(?: indicating when (?:the )?counts were taken)?", q):
        return True, "timestamp", facts + ("clock=" + ":".join(stamp.groups()[3:5]) + stamp[6],)
    if re.fullmatch(rf"(?:does )?{_DOC} (?:record|list) any items with (?:expiration|expiry) dates"
                    r" that (?:have )?(?:already )?passed", q):
        expiries = []
        for name, qty, par, *notes in table:
            if not notes:
                continue
            if re.search(r"\b(?:exp\w*|expired|use.by)\b", notes[0]):
                m = re.fullmatch(r"exp (\d{1,2})/(\d{1,2})(?: - rotate!?)?", notes[0])
                _check(m and int(m[2]) > 12)
                expiry = date(today.year, int(m[1]), int(m[2]))
                _check(abs((expiry - today).days) < 90)
                expiries.append(expiry)
        _check(expiries)
        return min(expiries) < today, "expiry_date", facts + (f"as_of={today}", f"earliest={min(expiries)}")


def _distributions(q, rows, body):
    section = _section(rows, "inventory reconciliation:", r"display (?:signage|equipment)(?: & materials)?:")
    counts = []
    for i, line in section:
        if not line.startswith("beginning count:"):
            continue
        group = [(n, s) for n, s in section if i <= n <= i + 3]
        amts = []
        units = set()
        for key in ("beginning count", "distributed to customers", "ending count", "damaged/unsalvageable"):
            _, m = _read(group, key + r": (\d{1,6})(?: ([a-z]+))?(?: \(([^)]+)\))?")
            amts.append(int(m[1]))
            if m[2]:
                units.add(m[2])
            else:
                _check(amts[-1] == 0)
            if m[3]:
                details = [re.fullmatch(r"(\d+) [a-z ]+", s) for s in m[3].split(", ")]
                _check(all(details) and sum(int(d[1]) for d in details) == amts[-1])
        _check(amts[0] == sum(amts[1:]) and len(units) == 1)
        counts.append((i, next(iter(units)), *amts))
    _check(len(counts) >= 2 and len({row[1] for row in counts}) == len(counts))
    for name in ("beginning count", "ending count", "distributed to customers", "damaged/unsalvageable"):
        _check(sum(s.startswith(name + ":") for n, s in section) == len(counts))
    facts = (f"categories={len(counts)}", "opening=distributed+ending+damaged")
    if re.fullmatch(rf"(?:does )?{_DOC} (?:describe|describes|explain|explains) (?:at least )?one "
                    r"(?:instance|case) of (?:damage|loss)(?: or unsalvageable material)? and "
                    r"explains? how (?:the )?(?:loss|damage) occurred (?:during|on) the shift", q):
        for i, _, _, _, _, lost in counts:
            if lost and any(n == i + 4 and re.match(r"\(?(?:spillage|breakage|dropped|damage from)\b", s)
                            and re.search(_CLOCK, s) and not _NEG.search(s) for n, s in section):
                return True, "loss_event", facts + (f"loss_line={i+3}", f"quantity={lost}")
    if re.fullmatch(rf"(?:does )?(?:the )?(?:supervisory|supervisor) (?:approval|review) (?:section )?"
                    r"(?:include|show) (?:a )?(?:signature|initials)(?:, initials,? or other verification mark)?"
                    r"(?: from (?:the )?reviewing supervisor)?", q):
        n, m = _read(rows, r"supervisor review: ([a-z]\. [a-z'-]+) date/time: (\d+/\d+/\d+) - " + _CLOCK)
        _check(not re.search(r"pending|unsigned|not signed|awaiting review", body))
        return True, "review_mark", facts + (f"review_line={n}", "initial-and-name-with-timestamp")
    if re.fullmatch(rf"{_DOC} (?:reports|documents) (?:customer )?(?:purchasing|buying) behavior "
                    r"(?:in a way that can be )?(?:compared|relative) to sampling activity(?: \(e\.g\., [^()]+\))?", q):
        n, m = _read(rows, r"conversion rate: (\d+) units sold / (\d+) samples distributed = (\d+\.\d)%")
        _, sale = _read(rows, r"total sales: (\d+) units = \$[\d,.]+")
        _check(m[1] == sale[1] and int(m[2]) > 0
               and [a[3] for a in counts if a[1] in {"cups", "samples"}] == [int(m[2])])
        ratio = Decimal(100) * int(m[1]) / int(m[2])
        _check(abs(ratio - Decimal(m[3])) <= Decimal(".05"))
        return True, "conversion", facts + (f"line={n}", f"rate={m[3]}%")
    if re.fullmatch(r"(?:customer )?traffic observations are (?:broken out|listed|shown) by "
                    r"(?:specific )?time periods (?:during|at) the event"
                    r"(?: rather than being only an overall summary)?", q):
        n, peaks = _read(rows, r"peak traffic periods: (.+)")
        slots = []
        for text in peaks[1].split(", "):
            m = re.fullmatch(_CLOCK + " - " + _CLOCK, text)
            _check(m)
            start, end = _clock(*m.groups()[:3]), _clock(*m.groups()[3:])
            _check(start < end and (not slots or slots[-1][1] <= start))
            slots.append((start, end))
        _check(len(slots) > 1)
        return True, "traffic_periods", facts + (f"line={n}", f"periods={len(slots)}")


def _requisition(q, rows):
    a, m = _read(rows, rf"date: ({_DATE})")
    ordered = _day(m[1])
    hours = r"\b(?:hours?|hrs?)\b"
    prefix = rf"(?:does )?{_DOC} (?:provide|specify|list|include)"
    existence = re.fullmatch(prefix + r" (?:a timeline or deadline|the exact date|a deadline) by which "
                             r"(?:the )?requested supplies must be (?:delivered|received)"
                             r"(?: to avoid (?:operational disruption|interruption of scheduled work))?", q)
    interval = re.fullmatch(rf"(?:delivery of (?:the )?requested supplies must occur|"
                            r"(?:the )?scheduled cleaning work (?:in other facility areas )?necessitates delivery)"
                            rf" within (?:the next )?({_Q}) (days?|{hours})(?: to support scheduled work)?", q)
    place = re.fullmatch(rf"{prefix} which (?:upcoming )?facility areas require cleaning "
                         r"that depends on (?:timely|prompt) (?:supply )?delivery", q)
    if existence or interval or place:
        j, m = _one(rows, r"^need (?:high priority )?delivery on [a-z ,/-]+ by ([a-z]+) (\d+)/(\d+) "
                    r"to maintain scheduled (?:buffing|cleaning) of ([a-z ]+) beginning ([a-z]+)\.")
        _check(a < j and int(m[3]) > 12 and not _NEG.search(m[0]))
        names = "monday tuesday wednesday thursday friday saturday sunday".split()
        due = date(ordered.year, int(m[2]), int(m[3]))
        days = (due-ordered).days
        _check(0 < days < 90 and names[due.weekday()] == m[1] and m[5] in names)
        _check(not any(n != j and re.search(r"\b(?:delivery|delivered|postponed|rescheduled)\b", s)
                       for n, s in rows))
        facts = (f"issued={ordered}", f"due={due}", f"line={j}", "area=" + m[4])
        if not interval:
            return True, "delivery_date", facts
        span = _amount(interval[1])
        if interval[2].startswith("day"):
            return days <= span, "delivery_days", facts + (f"within_days={span}",)
        # With no time of day, a deadline can span either side of 24*days.
        _check(span <= 24*(days-1) or span >= 24*(days+1))
        return span >= 24*(days+1), "delivery_hours", facts + (f"within_hours={span}",)
    if m := re.fullmatch(rf"(?:was )?(?:the )?(?:total )?(?:square footage cleaned|completed cleaning work|"
                         rf"floor area cleaned|square footage of floor area cleaned)(?: {_PERIOD})? "
                         rf"(?:covered )?({_CMP}) ({_Q}) (?:sq ft|square feet)(?: {_PERIOD})?", q):
        j, measure = _one(rows, rf"(?:^|[.!?] +)completed (?:cleaning|waxing) of [a-z0-9 -]+ "
                          rf"\((approx\. )?({_Q}) (?:sq ft|square feet)\)(?=[.!?] |[.!?]?$)")
        _check(not _NEG.search(dict(rows)[j]))
        _check(not any(n != j and re.search(r"sq ft|square feet|sq\. ?ft", s) for n, s in rows))
        value, bound = _amount(measure[2]), _amount(m[2])
        # A single job need not be the total for the period. Only a strict
        # lower bound follows, and an approximate report is not an exact area.
        _check(m[1] in {"more than", "greater than", "exceeds"} and value > bound)
        if measure[1]:
            unit = 10 ** (len(str(value)) - len(str(value).rstrip("0")))
            _check(value - Decimal(unit) / 2 > bound)
        return _compare("documented_area", j, value, m[1], bound, "sq ft")


def _equipment(q, rows, kind, descriptions):
    equipment = _section(rows, "equipment status:", "notes:")
    issues = []
    for n, s in equipment:
        if re.fullmatch(r"[\w ()\x22.-]+ - good working condition\.?", s):
            continue
        m = re.fullmatch(r"([\w ()\x22.-]+) - needs maintenance - ([a-z ,-]+)\. "
                         r"reported to ([a-z ]+) \(work order #(\d+)\)\.(?: still operational but not ideal\.)?", s)
        _check(m and not _NEG.search(m[2]) and int(m[4]) > 0)
        issues.append((n, m))
    _check(issues and len({m[4] for _, m in issues}) == len(issues))
    facts = tuple(f"line={n},order={m[4]},unit={m[1]},reported_to={m[3]}" for n, m in issues)
    if kind == "noul":
        if re.fullmatch(rf"(?:does )?{_DOC} (?:include|provide|list) work order numbers"
                        r"(?: or reference codes)? for (?:the )?(?:mechanical )?equipment (?:issues|problems)"
                        r"(?: identified)?", q):
            return True, "equipment_record", facts
        if re.fullmatch(r"(?:the )?(?:mechanical )?equipment work order documentation relates to "
                        r"(?:the )?floor polishing machine", q):
            _check(all(re.search(r"\bfloor (?:scrubber|polisher|buffer)\b", m[1]) for _, m in issues))
            return any(re.search(r"floor (?:polisher|buffer)", m[1]) for _, m in issues), "equipment_kind", facts
    elif kind == "score" and re.fullmatch(
            r"(?:review|determine|check) whether maintenance issues are "
            r"(?:linked to documented work orders|documented)"
            r"(?: so i can show i reported problems through the proper channel|"
            r" in a way that lets me track follow-through(?: \(e\.g\., whether there is corresponding work order documentation\))?)?", q):
        matches = [i for i, s in enumerate(descriptions)
                   if re.search(r"\b(?:all|every)\b", s) and re.search(r"\bmaintenance issues?\b", s)
                   and "work order" in s and "track" in s and not _NEG.search(s)
                   and not re.search(r"\d|omission|missing|incomplete|inconsistent|poor|partial|unclear|"
                                     r"lack|absent|fail|unlinked|insufficient|undocumented|unrecorded", s)]
        if len(matches) == 1:
            return matches[0], "issue_trace", facts


def resolve(q, labels, descriptions, body, kind):
    if (kind not in {"score", "noul"} or len(q) > 600 or len(body) > 40000
            or not re.search(r"(?im)^(?:item[ \t]+on hand|inventory reconciliation:|current inventory status:)", body)
            or _RISK.search(body.casefold()) or _NEG.search(q)):
        return
    raw = body.splitlines()
    rows = [(i, _norm(line)) for i, line in enumerate(raw, 1) if line.strip()]
    q = _norm(q).rstrip("?.")
    try:
        if kind == "noul" and re.search(r"(?im)^item[ \t]+on hand[ \t]+par[ \t]+notes?", body):
            result = _stock_count(q, raw, rows)
        elif kind == "noul" and "inventory reconciliation:" in body.casefold():
            result = _distributions(q, rows, _norm(body))
        elif "current inventory status:" in body.casefold() and "supplies requested" in body.casefold():
            result = (kind == "noul" and _requisition(q, rows)) or _equipment(q, rows, kind, descriptions)
        else:
            return
        if result:
            value, rule, facts = result
            if kind == "noul":
                value = labels.index(str(value).lower())
            return value, "stock." + rule, facts
    except (ValueError, ArithmeticError):
        return
