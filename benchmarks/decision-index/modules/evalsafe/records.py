"""Typed witnesses for claims about a supplied record.

Bounded grammars extract the asserted relation and the relevant observation.
An unmatched field, incompatible units and conflicting reports remain unknown.
No field is inferred from answer ordering or the absence of a search term.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence


_SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_COUNTS = {s: i for i, s in enumerate(_SMALL)}
_COUNTS.update({k: i * 10 for i, k in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
_N = r"(?:[0-9]{1,3}(?:,[0-9]{3}){1,3}|[0-9]{1,12})(?:\.[0-9]{1,6})?"
_Q = rf"(?:{_N}|(?:{'|'.join(_COUNTS)})(?:[- ](?:{'|'.join(_SMALL[1:10])})| (?:hundred|thousand))?)"
_CMP = r"more than|greater than|above|over|(?:exceed|exceeds|exceeded)|longer than|less than|below|under|shorter than|at least|at most|within|exactly|equals|is|was"
_HR = r"(?:hours?|hrs?|h)"
_TM = rf"(?:seconds?|sec|minutes?|mins?|{_HR}|days?|weeks?)"
_FACTORS = {u: f for f, names in ((1, "seconds second sec"), (60, "minute minutes min mins"),
                                   (3600, "hour hours hr hrs h"), (86400, "day days"),
                                   (604800, "week weeks")) for u in names.split()}
_DATE = r"(?:[a-z]{3,9} [0-9]{1,2},? [0-9]{4}|[0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}/[0-9]{1,2}/[0-9]{4})"
_MONTHS = "january february march april may june july august september october november december".split()
_CLOCK = r"(0?[1-9]|1[012]):([0-5][0-9]) (am|pm)"


def _amount(s):
    if s[0].isdigit():
        return Decimal(s.replace(",", ""))
    a, *b = s.replace("-", " ").split()
    v = _COUNTS[a]
    if b:
        if b[0] in {"hundred", "thousand"}:
            v *= 100 if b[0] == "hundred" else 1000
        elif v >= 20 and _COUNTS[b[0]] < 10:
            v += _COUNTS[b[0]]
        else:
            raise ValueError
    return Decimal(v)


def _day(s):
    if "/" in s:
        m, d, y = map(int, s.split("/"))
        if d <= 12 and m != d:
            raise ValueError("ambiguous date")
        return date(y, m, d)
    if s[0].isdigit():
        return date.fromisoformat(s)
    month, day, yr = s.replace(",", "").split()
    months = [i for i, m in enumerate(_MONTHS, 1) if month in (m[:3], m)]
    if len(months) != 1:
        raise ValueError
    return date(int(yr), months[0], int(day))


def _clock(h, m, period):
    return (int(h) % 12 + 12 * (period == "pm")) * 60 + int(m)


def _relation(op, a, b):
    if op in ("above", "greater than", "more than", "over", "longer than", "exceed", "exceeds", "exceeded"):
        return a > b
    if op in ("less than", "below", "under", "shorter than"):
        return a < b
    if op == "at least":
        return a >= b
    if op in ("within", "at most"):
        return a <= b
    if op in ("is", "equals", "was", "exactly"):
        return a == b
    raise ValueError


def _one(lines, pattern):
    hits = [(n, m) for n, s in lines for m in re.finditer(pattern, s)]
    if len(hits) != 1:
        raise ValueError
    return hits[0]


def _compare(field, n, actual, op, limit, unit):
    return _relation(op, actual, limit), field, (f"line={n}", f"value={actual}", f"{op}={limit}", f"unit={unit}")


def _duration(q, rows):
    test = re.fullmatch(
        rf"(?:the |does the |did the )?(?:total )?"
        r"(estimated (?:correction|repair|completion|processing) time|cycle time(?: per piece)?|"
        r"(?:planned )?(?:outage|downtime) duration|cache ttl(?: for search results)?|average session duration|"
        r"labor hours(?: for all phases combined)?|actual labor time|working life expectancy(?: stated for the prepared [a-z]+)?|"
        r"equipment was operating for|machine downtime|training session duration)"
        rf" ({_CMP}) ({_Q}) ({_TM})(?: (during the reporting period|at the time the [a-z]+ was detected|"
        r"excluding break periods|from (?:the )?time of mixing))?", q)
    if not test:
        return None
    subject, op, magnitude, unit, qualifier = test.groups()
    bound = _amount(magnitude) * _FACTORS[unit]
    key = subject
    if "outage duration" in key or "downtime duration" in key:
        if not any(re.search(r"\bplanned (?:system )?(?:outage|downtime)\b", line) for _, line in rows):
            return None
        n, start = _one(rows, rf"^start: {_CLOCK}( [a-z]{{2,4}})?$")
        k, end = _one(rows, rf"^end: {_CLOCK}( [a-z]{{2,4}})?(?: \(estimated\))?$")
        if start[4] != end[4] or k != n+1:
            return None
        delta = _clock(*end.groups()[:3]) - _clock(*start.groups()[:3])
        if delta <= 0:
            return None
        return _compare("outage", f"{n},{k}", 60 * delta, op, bound, "s")
    if subject == "average session duration":
        n, m = _one(rows, r"^(?:average|avg\.?) session duration: ([0-9]{1,3}):([0-5][0-9])$")
        # A session recorded as MM:SS or HH:MM yields the same truth
        # only when the ambiguity cannot change the comparison.
        t = int(m[1]) * 60 + int(m[2])
        if _relation(op, t, bound) == _relation(op, 60*t, bound):
            return _compare("session_duration_lower_bound", n, t, op, bound, "s")
        return None
    if subject.startswith("cache ttl"):
        if "search" in subject and not any(re.search(r"\bsearch\b|_search:", s) for n, s in rows):
            return None
        results = [(n, _amount(m[1]) * _FACTORS[m[2]]) for n, s in rows for p in (
            rf"^ttl: ({_N}) ?({_TM})$", rf"\b({_N}) ?({_TM}) ttl\b") for m in re.finditer(p, s)]
        if results and len({v for _, v in results}) == 1:
            return _compare("cache_ttl", ",".join(str(n) for n, _ in results), results[0][1], op, bound, "s")
        return None
    if subject.startswith("working life"):
        n, m = _one(rows, rf"^expected working life: ({_N})(?:[-–]({_N}))? ({_TM})(?: after [a-z]+)?$")
        a, b = _amount(m[1]) * _FACTORS[m[3]], _amount(m[2] or m[1]) * _FACTORS[m[3]]
        if a > b or _relation(op, a, bound) != _relation(op, b, bound) or (a < bound < b and op in ("equals","is","was","exactly")):
            return None
        return _relation(op, a, bound), "working_life", (f"line={n}", f"seconds={a}..{b}", f"{op}={bound}")
    key = {"cycle time per piece": "cycle time", "labor hours for all phases combined": "total labor",
           "labor hours": "total labor", "training session duration": "total duration",
           "equipment was operating for": "hour meter"}.get(subject, subject)
    n, m = _one(rows, rf"^{re.escape(key)}: ({_N}) ({_TM})(?: (.+))?$")
    value = _amount(m[1]) * _FACTORS[m[2]]
    tail = m[3]
    if tail:
        extra = re.fullmatch(rf"({_N}) ({_TM})", tail)
        if extra and _FACTORS[extra[2]] < _FACTORS[m[2]]:
            value += _amount(extra[1]) * _FACTORS[extra[2]]
        elif (key == "total labor" and tail.startswith("@ ")) or (subject == "cycle time per piece" and tail == "per piece"):
            pass
        elif not (subject.startswith("estimated ") and tail.startswith("(if ")):
            return None
    elif subject.endswith("per piece"):
        return None
    # Deducting nonnegative breaks can only reduce the duration.
    if qualifier == "excluding break periods":
        if _relation(op, value, bound) != _relation(op, 0, bound) or op in ("equals", "is", "was", "exactly"):
            return None
    return _compare("duration", n, value, op, bound, "s")


def _times(q, rows):
    # Event pairs require a common clock notation and unambiguous local time.
    gap = re.fullmatch(
        rf"([a-z]+(?:-[a-z]+)?) is scheduled to begin ({_CMP}) ({_Q}) ({_TM}) before the ([a-z]+) start time", q)
    if gap:
        n, a = _one(rows, rf"^{re.escape(gap[1])}: {_CLOCK}$")
        k, b = _one(rows, rf"^{re.escape(gap[5])}: {_CLOCK}(?= - |$)")
        delta = _clock(*b.groups()) - _clock(*a.groups())
        if delta >= 0 and abs(k - n) <= 4:
            return _compare("start_gap", f"{n},{k}", delta*60, gap[2], _amount(gap[3]) * _FACTORS[gap[4]], "s")
        return None
    specific = re.fullmatch(r"is a specific ([a-z]+(?:-[a-z]+)?) time stated down to the exact clock time", q)
    if specific:
        n, a = _one(rows, rf"^{re.escape(specific[1])}: {_CLOCK}$")
        return True, "start_clock", (f"line={n}", f"minute_of_day={_clock(*a.groups())}")
    if re.fullmatch(r"does the (?:sign|notice) indicate (?:what time|when) the (.+?) (?:began|started)", q):
        if not any("cleaning" in s for n, s in rows) or "cleaning" not in q:
            return None
        n, m = _one(rows, rf"^started: {_CLOCK} *(?:\||$)")
        return True, "start_clock", (f"line={n}", f"minute_of_day={_clock(*m.groups())}")
    if re.fullmatch(r"(?:the )?(?:report|record|log) specifies the exact time the incident began", q):
        n, m = _one(rows, rf"^date of incident: ({_DATE}) time: {_CLOCK}$")
        return True, "incident_log", (f"line={n}", f"date={_day(m[1])}", f"minute_of_day={_clock(*m.groups()[1:])}")
    weekend = re.fullmatch(r"(?:the |was the )?(scheduled appointment date|training session|labeling) "
                           r"(?:falls |was conducted |completed )?on a weekend(?: day| \(saturday or sunday\))?", q)
    if weekend:
        kind = weekend[1].split()[-1]
        context = {"date": "appointment", "session": "training session", "labeling": "label"}[kind]
        if not any(context in s for n, s in rows[:5]):
            return None
        n, m = _one(rows, rf"^date: (?:([a-z]+), )?({_DATE})$")
        day = _day(m[2])
        if m[1] and "monday tuesday wednesday thursday friday saturday sunday".split()[day.weekday()] != m[1]:
            return None
        return day.weekday() >= 5, "weekend", (f"line={n}", f"date={day}", f"weekday_mon0={day.weekday()}")
    follow = re.fullmatch(rf"does the follow-up appointment fall ({_CMP}) ({_Q}) (weeks?|days?) (?:of|after) the service date", q)
    booked = re.fullmatch(r"does it confirm a specific follow-up appointment \(with a date and/or time\) rather than only recommending one", q)
    if follow or booked:
        n, h = _one(rows, r"^next appointment scheduled:$")
        k, a = _one(rows, rf"^date of service: ({_DATE})$")
        j, b = _one(rows, rf"^date: ({_DATE}) at {_CLOCK}$")
        days = (_day(b[1]) - _day(a[1])).days
        if days <= 0 or j != n+1:
            return None
        if booked:
            return True, "followup_booked", (f"lines={k},{n},{j}", f"date={_day(b[1])}")
        return _compare("followup_delay", f"{k},{j}", days, follow[1], _amount(follow[2])*_FACTORS[follow[3]]/86400, "day")
    event = re.fullmatch(r"does the log record both a [\"“]first detected[\"”] date and a [\"“]most recently detected[\"”] date for the same fault code", q)
    if event:
        n, a = _one(rows, rf"^first (?:fail|detected): ({_DATE})$")
        k, b = _one(rows, rf"^last (?:fail|detected): ({_DATE})$")
        if k == n+1 and _day(a[1]) <= _day(b[1]) and any(
                re.match(r"^dtc [a-z][0-9]", s) for i, s in rows if 0 < n-i < 10):
            return True, "paired_fault_dates", (f"lines={n},{k}", f"first={_day(a[1])}", f"last={_day(b[1])}")
    deadline = re.fullmatch(rf"does the payment deadline fall within ({_Q}) days of the ([a-z]+)'s issuance date", q)
    if deadline:
        name = re.escape(deadline[2])
        n, m = _one(rows, rf"^payment (?:shall|must) be made within ({_Q})(?: \(([0-9]+)\))? days of the date of (?:this|the) {name}\.?$")
        v = _amount(m[1])
        if m[2] is None or v == _amount(m[2]):
            return _compare("relative_deadline", n, v, "within", _amount(deadline[1]), "day")


def _rates(q, rows):
    fee = re.fullmatch(
        rf"(?:the )?([a-z]+ (?:fee|charge)) for the ([a-z]+) (?:financing|facility|loan) "
        rf"(?:amounts to )?({_CMP}) ({_Q})(?:%| percent) of the (?:total credit commitment|credit facility amount|principal)", q)
    if fee:
        field = re.escape(fee[1])
        entity = re.escape(fee[2])
        n, m = _one(rows, rf"\b{entity} (?:financing |credit )?(?:facility|loan)\b[^.;]*?(?:\d+\.\d+%)?[^;]*?\b({_N})% {field}\b")
        return _compare("fee_rate", n, _amount(m[1]), fee[3], _amount(fee[4]), "%")
    retained = re.fullmatch(rf"(?:the )?([a-z]+ retention) rate across the ([a-z]+) ({_CMP}) ({_Q})(?:%| percent)(?: for the period under review)?", q)
    if retained:
        n, m = _one(rows, rf"\b{retained[1]}(?: rate)? (?:within|across) the {retained[2]} "
                    rf"(?:was|remained(?: strong)? at|stood at|reached) ({_N})%")
        return _compare("retention", n, _amount(m[1]), retained[3], _amount(retained[4]), "%")
    percent = re.fullmatch(rf"the adjusted ([a-z]+) represents an increase of ({_CMP}) ({_Q})% over the current \1 amount", q)
    if percent:
        n, m = _one(rows, rf"\bthe ({_N})% increase in (?:your|the) {percent[1]}\b")
        return _compare("percent_change", n, _amount(m[1]), percent[2], _amount(percent[3]), "%")
    amount = re.fullmatch(rf"(?:the )?disputed (?:total amount|charge total|charge) ({_CMP}) (?:\$({_N})|({_Q}) dollars)", q)
    if amount:
        n, m = _one(rows, rf"\b(?:unauthorized|disputed) charge of \$({_N})(?![0-9]|[,.][0-9])")
        if not any("disput" in s for i, s in rows):
            return None
        return _compare("contested_charge", n, _amount(m[1]), amount[1], _amount(amount[2] or amount[3]), "$")
    floor = re.fullmatch(rf"the minimum character count required (?:for search input )?before client-side validation "
                         rf"(?:allows submission|permits a search submission) is ({_Q})( characters?| or higher)", q)
    if floor:
        n, m = _one(rows, r"\bminimum ([0-9]{1,4}) characters? to trigger search\b")
        return _compare("character_minimum", n, int(m[1]), "at least" if floor[2] == " or higher" else "is",
                        _amount(floor[1]), "character")
    year = re.fullmatch(r"the vehicle's model year is ([0-9]{4}) or (newer|older)", q)
    if year:
        n, m = _one(rows, r"^year/make/model: ((?:19|20)[0-9]{2}) [a-z]+ \S+")
        return _compare("vehicle_year", n, int(m[1]), "at least" if year[2] == "newer" else "at most", int(year[1]), "year")
    count = re.fullmatch(rf"the production calls for (fewer than|more than|at least|exactly) ({_Q}) ([a-z ]+) roles", q)
    if count:
        n, m = _one(rows, rf"^([0-9]{{1,5}}) {re.escape(count[3])}s?(?: \([^()]+\))?$")
        return _compare("role_count", n, int(m[1]), count[1].replace("fewer", "less"), _amount(count[2]), "roles")
    chair = re.fullmatch(rf"is the assigned ([a-z]+) stationed at (?:chair|station) number ({_Q}) or (higher|lower)", q)
    if chair:
        n, m = _one(rows, rf"^{re.escape(chair[1])}: [a-z .'-]+ \((?:chair|station) ([0-9]+)\)$")
        return _compare("assigned_station", n, int(m[1]), "at least" if chair[3] == "higher" else "at most", _amount(chair[2]), "station")


def _typed(q, rows):
    """Predicates over an explicitly named and typed record value."""
    literal = re.fullmatch(r"(?:the )?([a-z -]+?) is (?:recorded|listed|shown) as [\"“]([a-z -]+)\.?[\"”]", q)
    if literal:
        field, expected = literal.groups()
        n, m = _one(rows, rf"^{re.escape(field)}: ([a-z -]+?)(?: \([0-9.]+/[0-9.]+\))?$")
        observed = m[1]
        if observed == expected:
            return True, "stated_label", (f"line={n}", f"field={field}", "same label")
        # Only compare conflicting names in a controlled rating or status scale.
        for scale in ({"exceeds expectations", "meets expectations", "below expectations"},
                      {"pass", "fail"}, {"approved", "rejected", "pending"}):
            if {observed, expected} <= scale:
                return False, "stated_label", (f"line={n}", f"field={field}", f"value={observed}", f"expected={expected}")
    unit_price = re.fullmatch(r"the unit price is listed per ([a-z]+) rather than per ([a-z]+)", q)
    if unit_price and unit_price[1] != unit_price[2]:
        n, m = _one(rows, rf"^(?:retail|unit) price: \${_N}/([a-z]+)$")
        if m[1] in unit_price.groups():
            return m[1] == unit_price[1], "price_unit", (f"line={n}", f"unit={m[1]}")
    if "telephone message" in rows[0][1] or "phone message" in rows[0][1]:
        if re.fullmatch(r"(?:the caller's full name is (?:captured|recorded) in the message|"
                        r"does the message identify the caller by their full name)", q):
            n, m = _one(rows, r"^from: [a-z][-a-z']+ (?:[a-z]\. )?[a-z][-a-z']+$")
            return True, "caller_name", (f"line={n}", "two name components")
        if re.fullmatch(r"the (?:note|message) includes the time of day the call came in", q):
            n, m = _one(rows, rf"^to: .+ date: [0-9/]+ time: {_CLOCK}$")
            return True, "call_time", (f"line={n}", f"minute_of_day={_clock(*m.groups())}")
        if re.fullmatch(r"does the message specify a preferred time window for the return call", q):
            n, m = _one(rows, r"\bprefers callback (before|after) (0?[1-9]|1[012]) ?(am|pm)\b")
            return True, "callback_window", (f"line={n}", f"{m[1]}={m[2]}{m[3]}")
    if re.fullmatch(r"the (?:document|record) identifies the specific professional who performed the services by name", q):
        n, m = _one(rows, r"^(technician|barber|stylist|service provider): [a-z][-a-z']+ (?:[a-z]\. )?[a-z][-a-z']+$")
        _one(rows, rf"^date of service: {_DATE}$")
        return True, "named_provider", (f"line={n}", f"role={m[1]}", "two name components")
    if re.fullmatch(r"the animal's sex is recorded on the (?:identification )?sheet", q):
        n, m = _one(rows, r"^sex: (male|female|heifer|bull|steer|cow|stallion|mare|gelding)$")
        return True, "explicit_category", (f"line={n}", "field=sex", f"designation={m[1]}")
    named = re.fullmatch(r"([a-z]+ [a-z]+)'s (?:hair )?([a-z]+) is documented as ([a-z]+) or ([a-z]+)", q)
    if named:
        k, who = _one(rows, r"^(?:name|client|customer): ([a-z]+ [a-z]+)(?: client #: [a-z0-9-]+)?$")
        n, obs = _one(rows, rf"^{re.escape(named[2])}: ([a-z]+)(?: - .+)?$")
        if who[1] == named[1] and obs[1] in (named[3], named[4]):
            return True, "named_attribute", (f"lines={k},{n}", f"attribute={named[2]}", f"value={obs[1]}")
    if re.fullmatch(r"the hour meter reading(?: at the time of the incident)? is recorded as a specific numeric value", q):
        n, m = _one(rows, rf"^hour meter: ({_N}) {_HR}$")
        return True, "meter_recorded", (f"line={n}", f"hours={_amount(m[1])}")
    if re.fullmatch(r"is the expected (?:repair )?turnaround expressed as a number of business days rather than a calendar-date promise", q):
        n, m = _one(rows, r"^expected (?:repair )?turnaround: ([0-9]+)(?:[-–]([0-9]+))? business days(?: per [a-z]+)?$")
        low, high = int(m[1]), int(m[2] or m[1])
        if 0 < low <= high:
            return True, "business_days", (f"line={n}", f"business-days={low}..{high}")
    if re.fullmatch(r"occurrence frequency counts are documented for at least one fault code", q):
        dtc = None
        for n, s in rows:
            if re.match(r"^dtc [a-z][0-9]", s):
                dtc = n
            m = re.fullmatch(r"occurrence count: ([0-9]+) events?(?: logged)?", s)
            if m and dtc and n-dtc <= 6:
                return True, "occurrence_count", (f"lines={dtc},{n}", f"events={m[1]}")
    device = re.fullmatch(r"(?:the )?([a-z]+) remained (?:non-operational|offline|out of service) "
                          r"(?:at the time this report was filed|after all documented troubleshooting procedures(?: were completed)?)", q)
    if device:
        n, m = _one(rows, rf"^{device[1]} remains (non-functional|operational|out of service|offline|online)\.")
        if "troubleshooting" in q and "after all attempted corrections" not in rows[n-1][1]:
            return None
        return m[1] not in ("operational", "online"), "current_status", (f"line={n}", f"state={m[1]}")
    if re.fullmatch(r"was a specific error code displayed on the ([a-z]+) control panel", q):
        device = q.split()[-3]
        n, m = _one(rows, r"^error code: ([a-z0-9.-]*[0-9][a-z0-9.-]*)\b")
        k, s = _one(rows, rf"\b{re.escape(device)} displayed (?:an )?error code\b")
        return True, "displayed_code", (f"lines={n},{k}", "field=error code")
    trade = re.fullmatch(r"(annual|weekly|daily|monthly) maintenance includes inspection of (?:the )?(?:sacrificial )?([a-z]+)", q)
    if trade:
        n, m = _one(rows, rf"^{trade[1]}: inspect (?:the )?{trade[2]}(?: rod)?$")
        return True, "scheduled_inspection", (f"line={n}", f"frequency={trade[1]}", f"item={trade[2]}")
    if re.fullmatch(r"the below-standard grade count is recorded as exactly ([0-9]+) pieces", q):
        n, total = _one(rows, r"^total pieces sorted: ([0-9]{1,7})$")
        amounts = []
        for line_no, line in rows:
            item = re.fullmatch(r"(premium grade|standard grade|below standard) \.+ ([i ]+) \(([0-9]+) pcs\)", line)
            if item:
                if item[2].count("i") != int(item[3]):
                    return None
                amounts.append((item[1], int(item[3]), line_no))
        count = len(amounts)
        if not count or count % 3 or sum(x[1] for x in amounts) != int(total[1]):
            return None
        if [x[0] for x in amounts] != ["premium grade", "standard grade", "below standard"]*(count//3):
            return None
        v = sum(x[1] for x in amounts if x[0] == "below standard")
        return _compare("grade_sum", ",".join(str(x[2]) for x in amounts)+(f",{n}"), v, "exactly",
                        int(q.split()[-2]), "pieces")


def _norm(s):
    # Preserve SI prefix case before folding the rest of the document.
    # Unicode U+2126 OHM SIGN and U+03A9 GREEK CAPITAL LETTER OMEGA
    # are canonically equivalent. Lower-case omega isn't the unit symbol.
    s = re.sub(r"(?<!\w)M[ΩΩ]\b", "megohms", s)
    s = re.sub(r"(?<!\w)m[ΩΩ]\b", "milliohms", s)
    return " ".join(s.casefold().replace("’","'").split())


def propose(question, choices, materials, kind):
    if (kind != "noul" or not isinstance(question, str) or len(question) > 600
            or not isinstance(choices, (tuple, list)) or len(choices) != 2
            or not isinstance(materials, (tuple, list)) or len(materials) != 1
            or not isinstance(materials[0], dict)):
        return None
    body = materials[0].get("本文")
    if not isinstance(body, str) or not body.strip() or len(body) > 100000:
        return None
    labels = []
    for option in choices:
        if not isinstance(option, str):
            return None
        label, _, criterion = option.partition(":")
        if not criterion.strip():
            return None
        labels.append(_norm(label))
    if set(labels) != {"true", "false"}:
        return None
    q = _norm(question).removesuffix(".").removesuffix("?")
    lines = [_norm(line) for line in body.splitlines()]
    rows = [(i, re.sub(r"^(?:[•*-]|[0-9]+[.)]) ", "", line)) for i, line in enumerate(lines, 1)]
    try:
        result = _duration(q, rows) or _times(q, rows) or _rates(q, rows) or _typed(q, rows) or _summary(q, rows)
        if not result:
            from .forms import resolve
            result = resolve(q, rows)
        if not result:
            from .business import resolve as business_resolve
            result = business_resolve(q, rows)
        if not result:
            from .ledger import resolve as ledger_resolve
            result = ledger_resolve(q, rows)
        if not result:
            from .reconcile import resolve as reconcile
            result = reconcile(q, rows)
    except (ValueError, ArithmeticError):
        return None
    if result is None:
        return None
    truth, rule, facts = result
    digest = sha256(json.dumps([question, sorted(choices), body, kind], ensure_ascii=False).encode()).hexdigest()
    return Evidence(labels.index(str(truth).lower()), "evalsafe.records." + rule, facts + ("input_sha256=" + digest,))


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < 2:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(1-proof.index, proof.rule, proof.facts)


def _summary(q, rows):
    if "webinar" in q:
        n, heading = _one(rows, r"^webinar series: (.+)")
        block = [(i, s) for i, s in rows if n < i < n+12]
        if re.fullmatch(r"were average webinar engagement durations .+", q):
            req = re.fullmatch(rf"were average webinar engagement durations ({_CMP}) ({_Q}) ({_TM})", q)
            if req:
                k, watch = _one(block, rf"^(?:avg\.?|average) watch time: ({_N}) ({_TM})(?: \([^)]+\))?$")
                return _compare("watch_time", f"{n},{k}", _amount(watch[1])*_FACTORS[watch[2]],
                                req[1], _amount(req[2])*_FACTORS[req[3]], "s")
        req = re.fullmatch(rf"did the webinar series generate ({_CMP}) ({_Q}) ([a-z]+) leads in total", q)
        if req:
            k, leads = _one(block, rf"^leads generated: ({_N}) {req[3]}$")
            return _compare("lead_total", f"{n},{k}", _amount(leads[1]), req[1], _amount(req[2]), req[3])
        req = re.fullmatch(r"was the webinar attendance rate \(attendees as percentage of registrants\) "
                           rf"({_CMP}) ({_N})% for the ([a-z]+) sessions", q)
        if req and req[3] in _MONTHS and re.search(r"\(" + req[3][:3] + r"(?:[a-z]+)? [0-9, ]+\)", heading[1]):
            k, reg = _one(block, rf"^registration: ({_N}) total$")
            j, present = _one(block, rf"^attendance: ({_N}) \(({_N})% attendance rate\)$")
            den, num = _amount(reg[1]), _amount(present[1])
            if 0 < den and 0 <= num <= den and abs(100*num-den*_amount(present[2])) <= den*Decimal("0.05"):
                return _compare("attendance_percent", f"{n},{k},{j}", 100*num, req[1], den*_amount(req[2]), "registrants x percent")
    # Asking about departmental phone numbers does not require a customer
    # callback entry. Parse the specific predicate before reading its field.
    time_query = q == "was the customer's preferred callback time specified as morning hours"
    preference = re.fullmatch(r"the customer's preferred follow-up method is (email|phone) rather than (phone|email)", q)
    if time_query or preference:
        n, callback = _one(rows, r"\bconfirmed callback number .{0,50}\(mobile [–-] prefers (call|email) (?:btwn|between) "
                           r"(1[012]|[1-9])[-–](1[012]|[1-9]) (am|pm)(?: [a-z]{2,4})?\)")
        if time_query:
            if int(callback[2]) < int(callback[3]) < 12 and callback[1] == "call":
                return callback[4] == "am", "contact_period", (f"line={n}", f"period={callback[4]}")
        if preference and preference[1] != preference[2]:
            method = "phone" if callback[1] == "call" else "email"
            return method == preference[1], "contact_preference", (f"line={n}", f"method={method}")
    if "center of gravity" in q:
        n, limits = _one(rows, rf"^\[x\] weight distribution verified within cg envelope \(station ({_N})[-–]({_N})\)$")
        low, high = map(_amount, limits.groups())
        if low >= high:
            return None
        facts = (f"line={n}", f"station_range={low}..{high}")
        if re.fullmatch(r"the forward and aft center of gravity limits are numerically stated on the form rather than referenced externally", q):
            return True, "printed_limits", facts
        if re.fullmatch(r"the calculated center of gravity falls within the approved operational envelope limits specified for the aircraft type", q):
            k, pos = _one(rows, rf"^calculated cg position: station ({_N}) \((within|outside) limits\)$")
            within = low <= _amount(pos[1]) <= high
            if within == (pos[2] == "within"):
                return within, "range_verification", facts + (f"reading_line={k}",f"station={pos[1]}")
    if "boarding pass" in q:
        m = re.fullmatch(r"(?:the passenger's boarding pass displayed (?:a )?(?:tsa )?precheck indicator(?: at the time of screening)?|"
                         r"did the passenger's boarding pass indicate eligibility for expedited screening)", q)
        if m:
            n, text = _one(rows, r"\b(?:his|her|the|their) boarding pass (did not display|displayed) (?:the |a )?(?:tsa )?precheck indicator\b")
            return text[1] == "displayed", "explicit_indicator", (f"line={n}", f"predicate={text[1]}")
    if re.fullmatch(r"was reimbursement requested for the full cost of parts and labor", q):
        n, m = _one(rows, r"^(?:.*\. )?request$")
        k, line = _one(rows, r"^full (?:parts and labor|labor and parts) reimbursement\b")
        if n+1 == k:
            return True, "reimbursement_scope", (f"lines={n},{k}", "full parts and labor")
    if re.fullmatch(r"does the thread specify a fixed dollar amount for the initial placement fee(?: \(not just [“\"]budget[”\"] or a range\))?", q):
        n, m = _one(rows, rf"^compensation: \$({_N}) for initial placement(?:$| \+ )")
        return True, "fixed_fee", (f"line={n}", f"placement_usd={_amount(m[1])}")
    if re.fullmatch(r"the total guaranteed compensation (.+)", q):
        m = re.fullmatch(rf"the total guaranteed compensation ({_CMP}) (?:({_Q}) dollars|\$({_N}))", q)
        if m:
            n, fee = _one(rows, rf"^performance fee: \$({_N})$")
            k, deposit = _one(rows, rf"^deposit(?: \([0-9]+%\))?: \$({_N})\b")
            j, balance = _one(rows, rf"^balance: \$({_N})\b")
            if _amount(fee[1]) == _amount(deposit[1])+_amount(balance[1]):
                return _compare("fee_reconciliation", f"{n},{k},{j}", _amount(fee[1]), m[1], _amount(m[2] or m[3]), "$")
    phase = re.fullmatch(rf"the total time allocated across the phases sums to exactly ({_Q}) minutes", q)
    if phase:
        n, header = _one(rows, r"^format \(([0-9]+) minutes\):$")
        parts = [(i, int(m[1])) for i, s in rows if n < i <= n+8
                 if (m := re.search(r"\(([0-9]+) min\)$", s))]
        if len(parts) >= 2 and sum(x[1] for x in parts) == int(header[1]):
            return _compare("phase_sum", ",".join(str(i) for i, _ in parts), int(header[1]), "exactly", _amount(phase[1]), "min")
    if "participant roster" in q or "individual assessment scores" in q or "distinct departments" in q:
        n, total = _one(rows, r"^total participants: ([0-9]{1,4})$")
        k, start = _one(rows, r"^no\. \| name \| emp id \| department \|")
        people = [s.split(" | ") for i, s in rows if k < i < n and re.match(r"[0-9]+ \|", s)]
        if (not people or len(people) != int(total[1]) or any(len(row) < 4 for row in people)
                or any(not row[1] or not row[2].isdigit() or not row[3] for row in people)
                or len({r[2] for r in people}) != len(people)):
            return None
        roster = re.fullmatch(rf"exactly ({_Q}) employees appear on the participant roster with identifying details for each", q)
        if roster:
            return _compare("roster_count", f"{k}..{n}", len(people), "exactly", _amount(roster[1]), "employees")
        dept = re.fullmatch(rf"does the roster show participants coming from ({_CMP}) ({_Q}) distinct departments", q)
        if dept:
            return _compare("department_count", f"{k}..{n}", len({p[3] for p in people}), dept[1], _amount(dept[2]), "departments")
        spread = re.fullmatch(rf"the difference between the highest and lowest individual assessment scores spans ({_CMP}) ({_Q}) percentage points", q)
        if spread:
            j, shape = _one(rows, r"^no\. \| name \| .+ \| total score \| status$")
            table = [s.split(" | ") for i, s in rows if i > j and re.match(r"[0-9]+ \|", s)]
            if len(table) != len(people) or any(row[:2] != person[:2] for row,person in zip(table,people)):
                return None
            scores = [row[-2].split("/") for row in table]
            if (any(len(r) != 2 or not all(re.fullmatch("[0-9]{1,5}", z) for z in r) for r in scores)
                    or len({r[1] for r in scores}) != 1):
                return None
            divisor = int(scores[0][1])
            points = [int(r[0]) for r in scores]
            if 0 < divisor and max(points) <= divisor:
                return _compare("score_range", j, 100*(max(points)-min(points)), spread[1],
                                divisor*_amount(spread[2]), "points x percent")
