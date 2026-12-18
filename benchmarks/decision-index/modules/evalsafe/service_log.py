"""Check service logs using dated headers, closed task lists and receipt sums.

No inventory sufficiency, clinical assessment, hygiene decision or product
advice is inferred. A rubric needs an independently established record and
one matching description, never an assumed scale direction.
"""
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from .forms import _read, _fact
from .records import _amount, _compare, _clock, _day, _norm, _CLOCK, _CMP, _DATE, _Q


def _require(test):
    if not test:
        raise ValueError("unverified service record")


def _section(rows, start, end):
    i, _ = _read(rows, start)
    j, _ = _read(rows, end)
    _require(i < j)
    return [(n, s) for n, s in rows if i < n < j]


def _has(text, pattern):
    return re.search(r"\b(?:" + pattern + r")\b", text)


def _option(opts, patterns, rule, *facts):
    matches = []
    for i, (label, text) in enumerate(opts):
        scope = re.sub(r"\bno (?:gaps|ambiguity)\b", "", label + " " + text)
        if _has(scope, r"missing|unclear|not|no|partial\w*|incomplete|ambiguous|insufficient|"
                r"absent|lacks?|doesn't|cannot|unidentified|but|unreliable|inaccurate|incorrect"):
            continue
        if all(_has(text, p) for p in patterns):
            matches.append(i)
    _require(len(matches) == 1)
    return matches[0], rule, facts


def _window(rows):
    line, m = _read(rows, rf"time: {_CLOCK} [-–] {_CLOCK} \((?:([0-9]+) (?:hrs?|hours?) ?)?"
                          r"(?:([0-9]+) (?:min|minutes?))?\)")
    start, end = (_clock(*m.groups()[j:j+3]) for j in (0, 3))
    minutes = 60 * int(m[7] or 0) + int(m[8] or 0)
    _require(end - start == minutes > 0 and (not m[7] or int(m[8] or 0)<60))
    return line, start, end


def _tasks(q, rows):
    count = re.search(rf"\b({_CMP}) ({_Q}) (?:individual )?(?:entries|tasks|items)\b", q)
    checked = _section(rows, r"task checklist - initial upon completion", r"(?:equipment/)?supply notes:")
    _require(checked and sum(s.startswith("[") for _, s in rows) == len(checked))
    tasks = []
    for n, line in checked:
        m = re.fullmatch(r"\[x\] (0?[1-9]|1[012]):([0-5]\d) ?(am|pm) - (.+) \(([a-z]{2,4})\)", line)
        _require(m and not _has(m[4], "pending|unfinished|skipped|unable|incomplete|missed|not"))
        tasks.append((_clock(*m.groups()[:3]), m[4], m[5]))
    times = [t[0] for t in tasks]
    _require(times == sorted(times))
    first, last = checked[0][0], checked[-1][0]
    fact = f"rows={first}-{last}"
    if count and _has(q, "number|count") and _has(q, "cleaning tasks") and not _has(q, "per|before|after|during|excluding"):
        return _compare("task_count", f"{first}-{last}", len(tasks), count[1], _amount(count[2]), "entries")
    if _has(q, "mopping") and _has(q, "completion times|timestamps") and _has(q, "documented|recorded"):
        mops = sum(bool(_has(task, "mopped|mopping")) for _, task, _ in tasks)
        if mops and not _has(q, "before|during|after|interval|frequency"):
            return _fact(first, "timestamped_tasks", fact, f"mops={mops}")
    if _has(q, "abbreviations|shorthand") and _has(q, "cleaning activities|cleaning tasks"):
        hits = sum(bool(re.search(r"\bw/ |\b(?:foh|boh)\b", task)) for _, task, _ in tasks)
        if hits and _has(q, "some|any|at least one"):
            return _fact(first, "task_shorthand", fact, f"abbreviated={hits}")
    if (_has(q, "any cleaning task") and _has(q, "remain incomplete|left unfinished")
            and not any(_has(s, "incomplete|unfinished|couldn't|unable|missed|didn't|deferred|skipped") for _, s in rows)):
        return _fact(first, "completed_checklist", fact, f"checked={len(tasks)}", truth=False)
    if _has(q, "first half") and _has(q, "same employee|single employee") and _has(q, "all cleaning tasks"):
        _, hdr = _read(rows, rf"date: {_DATE} shift: (am|pm) \((\d{{1,2}}):([0-5]\d)-(\d{{1,2}}):([0-5]\d)\)"
                              r" clerk: [a-z'-]+, [a-z]\.?")
        _require(0 < int(hdr[2]) <= 12 and 0 < int(hdr[4]) <= 12)
        start = _clock(hdr[2], hdr[3], hdr[1])
        length = (60*(int(hdr[4])-int(hdr[2])) + int(hdr[5])-int(hdr[3])) % 720
        _require(0 < length <= 600 and start <= times[0] <= times[-1] <= start + length)
        before = [who for t, _, who in tasks if (t-start)*2 < length]
        _require(len(before) >= 2 and all((t-start)*2 != length for t in times))
        return _fact(first, "first_half_initials", fact, f"minutes={length}", f"distinct={len(set(before))}",
                     truth=len(set(before)) == 1)
    gap = re.search(rf"\bintervals of ({_Q}) hours? or less", q)
    if gap and _has(q, "tables") and _has(q, "wiped") and _has(q, "throughout"):
        wipes = [(t, task) for t, task, _ in tasks if _has(task, "tables?|seats?|chairs?")]
        _require(wipes and all(_has(task, "wiped") for _, task in wipes))
        longest = max(b-a for a,b in zip([times[0]] + [t for t,_ in wipes], [t for t,_ in wipes] + [times[-1]]))
        if longest > _amount(gap[1])*60:
            return _fact(first, "table_wipe_gap", fact, f"gap-minutes={longest}", truth=False)


def _during_shift(h, m, start, end):
    candidates = [_clock(h, m, part) for part in ("am", "pm")]
    found = [t for t in candidates if start <= t <= end]
    _require(len(found) == 1)
    return found[0]


def _dishes(q, rows, opts, kind):
    header, staff = _read(rows, rf"date: ({_DATE}) shift: [a-z ]+ attendant: [a-z. '-]+")
    _day(staff[1])
    n, duration = _read(rows, rf"start time: {_CLOCK} end time: {_CLOCK}")
    start, end = (_clock(*duration.groups()[i:i+3]) for i in (0,3))
    _require(0 < end - start < 720 and header < n)
    if kind == "score":
        if _has(q, "shift") and _has(q, "ownership|who i am") and _has(q, "hours") and header <= 6 and n <= 10:
            return _option(opts, ["staff|attendant", "date", "exact", "shift", "standard|easy-to-find"],
                           "shift_header", f"date-and-staff-line={header}", f"window-line={n}")
        if _has(q, "assigned shift") and _has(q, "staff member") and _has(q, "activities"):
            log = _section(rows, "activity time log:", "source breakdown:")
            minutes = []
            for _, line in log:
                m = re.fullmatch(r"(\d{1,2}):([0-5]\d) - .+", line)
                _require(m and 0 < int(m[1]) <= 12)
                minutes.append(_during_shift(*m.groups(), start, end))
            _require(minutes == sorted(minutes) and minutes[0] == start and minutes[-1] == end
                     and "handoff complete" in log[-1][1])
            return _option(opts, ["staff", "shift", "handoff"], "staff_window", f"header={header}",
                           f"minutes={end-start}", f"handoff-line={log[-1][0]}")
        return
    if kind != "noul":
        return
    if _has(q, r"dishware inventory|inventory status|clean.dishware") and _has(q, r"times?|once|points?"):
        notes = _section(rows, "supply notes:", "notes: .+")
        moments = set()
        for _, line in notes:
            m = re.fullmatch(r"(?:\*\* )?(\d{1,2}):([0-5]\d) - (.+)", line)
            if not m:
                _require(not re.search(r"\d", line))
                continue
            _require(0 < int(m[1]) <= 12 and _has(m[3], "mugs|glasses|plates|cups|bowls")
                     and _has(m[3], "adequate|low|clean|stock") and not _has(m[3], "will|plan|scheduled"))
            moments.add(_during_shift(m[1], m[2], start, end))
        if moments and _has(q, "more than once"):
            return _compare("stock_checks", n, len(moments), "more than", 1, "times")
        m = re.search(rf"\b({_Q}) or more (?:distinct )?(?:points|times)", q)
        if m:
            return _compare("stock_checks", n, len(moments), "at least", _amount(m[1]), "times")
    if _has(q, "backup stock") and _has(q, "storage") and _has(q, "shortages"):
        i, _ = _read(rows, r"(?:\*\* )?\d+:\d\d - [a-z: ]+running low [a-z ]+ - restocked from (?:[a-z]+ )*reserve")
        return _fact(i, "restocked_from_reserve", "shortage-and-response")
    if _has(q, "breakage incident") and _has(q, "item type|specific item"):
        line, notes = _read(rows, "notes: .+")
        if (re.search(r"\bno breakage\.", notes[0]) and
                sum(len(re.findall(r"\bbreakage|\bbroke|\bshatter", s)) for _, s in rows)==1):
            return _fact(line, "no_breakage", "explicit-none", truth=False)
    if _has(q, "dishwashing|dishwasher") and _has(q, "machine|equipment|setup"):
        i, notes = _read(rows, "notes: .+")
        _require(re.search(r"\bdishwasher(?: \([a-z ]+\))? ran (?:smoothly|smooth|normally) all shift\.", notes[0])
                 and not any(_has(s, "downtime|stopped|fault|delay|malfunction|except|issue|repair|interrupted|broken")
                             for _, s in rows))
        if _has(q, "operating normally") and _has(q, "entire shift"):
            return _fact(i, "machine_status", "running-all-shift")
        if _has(q, "not fully operational") and _has(q, "notes"):
            return _fact(i, "machine_status", "running-all-shift", truth=False)


def _bill(rows):
    items = _section(rows, "services rendered:", "products used:")
    prices = {}
    for n, s in items:
        if "$" not in s:
            _require(s.startswith("- "))
            continue
        m = re.fullmatch(r"([a-z][a-z &/-]+) \$(\d+\.\d\d)", s)
        _require(m and m[1] not in prices and Decimal(m[2]) > 0)
        prices[m[1]] = Decimal(m[2])
    _require(prices)
    n, sub = _read(rows, r"subtotal: \$(\d+\.\d\d)")
    _, tax = _read(rows, r"sales tax \((\d+(?:\.\d+)?)%\): \$(\d+\.\d\d)")
    _, tip = _read(rows, r"gratuity \((\d+(?:\.\d+)?)%\): \$(\d+\.\d\d)")
    _, total = _read(rows, r"total: \$(\d+\.\d\d)")
    j, grand = _read(rows, r"grand total: \$(\d+\.\d\d)")
    v = Decimal(sub[1])
    _require(sum(prices.values()) == v and Decimal(total[1]) == v + Decimal(tax[2])
             and Decimal(grand[1]) == Decimal(total[1]) + Decimal(tip[2]))
    for entry in (tax, tip):
        _require((v*Decimal(entry[1])/100).quantize(Decimal(".01")) == Decimal(entry[2]))
    return prices, (f"lines={n}-{j}", f"subtotal={sub[1]}", f"tax={tax[2]}", f"tip={tip[2]}", f"total={grand[1]}")


def _receipt(q, rows, opts, kind):
    if kind=="noul" and _has(q, "timeframe|interval") and _has(q, "next") and _has(q, "recommend"):
        n,m = _read(rows, r"recommend next [a-z ]+ appointment in (\d+)-(\d+) weeks for [a-z -]+")
        _require(0 < int(m[1]) <= int(m[2]))
        return _fact(n, "suggested_interval", f"weeks={m[1]}-{m[2]}")
    n, m = _read(rows, rf"date of service: ({_DATE})")
    _day(m[1])
    i, start, end = _window(rows)
    j, _ = _read(rows, r"stylist: [a-z'-]+ [a-z'-]+")
    facts = (f"service-date-line={n}", f"provider-line={j}", f"time-line={i}", f"minutes={end-start}")
    if kind=="noul":
        test = re.search(rf"\b({_CMP}) ({_Q}) (hours?|minutes?)\b", q)
        if test and _has(q, "service duration") and not _has(q, "estimated|excluding|less than half"):
            bound = _amount(test[2])*(60 if test[3].startswith("hour") else 1)
            return _compare("service_duration", i, end-start, test[1], bound, "minutes")
    if kind=="score":
        if _has(q,"who performed") and _has(q,"when|accountability"):
            return _option(opts, ["full date", "provider", "time|duration"], "provider_date", *facts)
        if _has(q,"timing") and _has(q,"duration") and _has(q,"scheduling"):
            return _option(opts, ["date", "start time", "end time", "duration", "full|precise"],
                           "service_window", *facts)
    if kind=="choice" and _has(q, "who") and _has(q, "performed") and _has(q, "services"):
        _require(sum(bool(_has(s, "stylists?|provider|performed by|assistant")) for _, s in rows)==1)
        return _option(opts, ["one professional|single provider", "identified|named"], "one_stylist", *facts)
    prices, summary = _bill(rows)
    if kind=="noul":
        if _has(q, "tax rate|tax basis") and _has(q, "state|show|list"):
            return True, "tax_basis", summary
        if _has(q, "itemized services") and _has(q, "gloss|toner") and any(_has(s, "toner|gloss") for s in prices):
            return True, "priced_service", summary
        count = re.search(rf"\b({_CMP}) ({_Q}) (?:separate |distinct )?services", q)
        if count and _has(q, "itemized|itemised") and _has(q, "prices|priced"):
            return _compare("priced_services", n, len(prices), count[1], _amount(count[2]), "services")
    if kind=="choice" and _has(q, "charged for") and _has(q, "amount due|total"):
        return _option(opts, ["every service|all services","total","matched|reconciled","no gaps"], "receipt_sum", *summary)
    k, _ = _read(rows, "payment method: .+")
    a, _ = _read(rows, r"authorization code: [a-z0-9-]+")
    _read(rows, r"transaction #: [a-z0-9-]+")
    t, paid = _read(rows, rf"payment approved: {_CLOCK}")
    _require(k < a < t and _clock(*paid.groups()) >= end
             and not any(_has(s, "refund|declined|void|reversed|partial payment|failed|deposit|unpaid") for _,s in rows))
    if kind=="score":
        if _has(q, "payment transaction") and _has(q, "reconciliation|tracking"):
            return _option(opts, ["complete", "method", "amount", "authorization", "gratuity"], "payment_fields", *summary)
        if _has(q, "pricing") and _has(q, "payment") and _has(q, "verify"):
            return _option(opts, ["itemized", "subtotal", "tax", "gratuity", "amount"], "verified_bill", *summary)
        if _has(q, "when") and _has(q, "transaction occurred"):
            return _option(opts, ["service", "payment","timestamps", "processed"], "payment_time", *facts, f"paid-line={t}")


def _appointments(q, rows, opts, kind):
    if kind != "noul":
        return
    if _has(q, "lifestyle") and _has(q, "limited time") and _has(q, "styling"):
        line, m = _read(rows, r"lifestyle: .+limited (?:morning |daily )?styling time \((\d+) min max\).*")
        _require(int(m[1]) > 0)
        return _fact(line, "time_budget", f"minutes-max={m[1]}")
    i, start = _read(rows, rf"(?:phone: .+ )?date: ({_DATE})")
    day = _day(start[1])
    upcoming = _section(rows, "next appointments?:", "ongoing schedule:")
    visits, length = [], []
    for n, line in upcoming:
        when = re.fullmatch(rf"[•-] ([a-z &-]+): schedule for ({_DATE}) \((\d+) weeks?(?: from today)?\)", line)
        if when:
            weeks = int(when[3])
            _require(weeks > 0 and (_day(when[2])-day).days == 7*weeks)
            visits.append((n, weeks, when[1]))
        else:
            m = re.fullmatch(r"[•-] allow ([1-9])-hour appointment window", line)
            _require(m and visits)
            length.append((visits[-1][0], int(m[1])))
    _require(visits and [w for _,w,_ in visits] == sorted(set(w for _,w,_ in visits)))
    bound = re.search(rf"\b(within|at most|less than) ({_Q}) weeks?\b", q)
    if bound and _has(q, "follow.up appointment") and _has(q, "initial service"):
        return _compare("first_followup", f"{i},{visits[0][0]}", visits[0][1], bound[1], _amount(bound[2]), "weeks")
    if _has(q, "same visit") and _has(q, "service components") and _has(q, r"reserve|schedul\w*"):
        count = re.search(rf"\bat least ({_Q}) (?:distinct |separate )?service components", q)
        if count and len(length) == 1:
            index, hours = length[0]
            _, _, components = next(t for t in visits if t[0] == index)
            services = components.removesuffix(" service").split(" & ")
            if len(set(services)) == len(services) and all(re.fullmatch("[a-z]+", x) for x in services):
                return _compare("combined_visit", index, len(services), "at least", _amount(count[1]), "components")


def _barber(q, rows, opts, kind):
    if kind != "score":
        return
    i, start, end = _window(rows)
    n, _ = _read(rows, "appointment status: confirmed")
    _require(not any(_has(line, "cancelled|canceled|rescheduled|changed|void|tentative|unconfirmed")
                     for _, line in rows))
    if _has(q, "workstation") and _has(q, "logistics|assigned|assignment"):
        j, m = _read(rows, r"barber: [a-z. '-]+ \(station ([1-9]\d*)\)")
        return _option(opts, ["both", "barber", "workstation|station", "assigned"],
                       "station_assignment", f"staff-line={j}", f"station={m[1]}", f"minutes={end-start}")
    if _has(q, "payment status") and _has(q, "financial|price|pricing"):
        j, m = _read(rows, r"service price: \$(\d+\.\d\d)")
        _read(rows, "payment method: card on file")
        _read(rows, "billing status: pending completion")
        _require(Decimal(m[1])>0 and not any(_has(s, "prepaid|paid|refund|declined") for _,s in rows))
        return _option(opts, ["service price", "payment arrangement", "method"],
                       "service_payment", f"price-line={j}", "card-on-file", "billing-pending")
    if _has(q, "appointment duration") and _has(q, "schedule|scheduling"):
        return _option(opts, ["duration", "start", "end time", "clearly specified|reliable scheduling"],
                       "appointment_minutes", f"time-line={i}", f"minutes={end-start}")
    if _has(q, "confirmation status") and _has(q, "going forward"):
        return _option(opts, ["status", "confirmed", "cancelled|rescheduled", "clearly"],
                       "appointment_status", f"status-line={n}", "confirmed")


def propose(question, choices, materials, kind):
    if (kind not in ("noul", "choice", "score") or not isinstance(question, str) or len(question)>700
            or not isinstance(choices, (tuple, list)) or not 2<=len(choices)<=26
            or not isinstance(materials, (tuple, list)) or len(materials)!=1 or not isinstance(materials[0],dict)):
        return
    body = materials[0].get("本文")
    if not isinstance(body,str) or not 0<len(body)<=30000:
        return
    if not re.search(r"(?im)^\s*(?:.*cleaning log$|dishwashing tally sheet|service history receipt|"
                     r"appointment entry|client consultation\b)", body):
        return
    opts, labels = [], []
    for c in choices:
        if not isinstance(c,str) or len(c)>4000:
            return
        name, _, desc = c.partition(":")
        name, desc = _norm(name), _norm(desc)
        if not name or not desc or name in labels:
            return
        labels.append(name)
        opts.append((name,desc))
    if kind=="noul" and set(labels)!={"true","false"}:
        return
    if kind=="score" and not all(re.fullmatch(r"-?(?:0|[1-9]\d{0,4})", k) for k in labels):
        return
    q = _norm(question).rstrip("?.")
    if _has(q, r"never|except|false|inaccurate|ignore|failed|disputed|allergy|allergic|safety|unsafe|"
               r"sterile|medical|clinical|chemical|hazard|laboratory|hazardous|claim that|isn't|wasn't|doesn't"):
        return
    if _has(re.sub(r"\bnot (?:fully operational|just)\b", "", q), "not|exclude|excluding"):
        return
    rows = [(n, line) for n, s in enumerate(body.splitlines(), 1)
            if (line:=_norm(s)) and not re.fullmatch(r"[-=─═]{3,}", line)]
    if not rows or any(_has(line,"correction|superseded|erratum|retracted|override|revised") for _,line in rows):
        return
    try:
        if rows[0][1].endswith("cleaning log") and kind=="noul":
            answer = _tasks(q,rows)
        elif rows[0][1]=="dishwashing tally sheet":
            answer = _dishes(q,rows,opts,kind)
        elif any(line=="service history receipt" for _,line in rows):
            answer = _receipt(q,rows,opts,kind)
        elif rows[0][1].startswith("appointment entry") and "barber" in rows[0][1]:
            answer = _barber(q,rows,opts,kind)
        elif any(line.startswith("client consultation") for _,line in rows[:3]):
            answer = _appointments(q,rows,opts,kind)
        else:
            return
    except (ValueError, KeyError, IndexError, ArithmeticError, StopIteration):
        return
    if not answer:
        return
    value, rule, facts = answer
    if kind=="noul":
        if type(value)!=bool:
            return
        value = labels.index(str(value).lower())
    if type(value)!=int or not 0<=value<len(labels):
        return
    digest = sha256(json.dumps([kind,question,sorted(choices),body],ensure_ascii=False).encode()).hexdigest()
    return Evidence(value, "evalsafe.service_log."+rule, facts+("input_sha256="+digest,))
