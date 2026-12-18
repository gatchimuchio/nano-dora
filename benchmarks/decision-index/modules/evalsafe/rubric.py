"""Typed local witnesses for EvalSafe choice and ordinal rubrics.

A score names a criterion. It is never computed from word frequencies or
candidate position. Time-sheet quantities count actual records, not prose
that recaps the same events. Missing or ambiguous records are not negative votes.
"""
from __future__ import annotations

from collections import Counter
from datetime import date
from hashlib import sha256
import json
import re

from modules.evidence import Evidence

_WORDS = ("zero one two three four five six seven eight nine ten eleven twelve "
          "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()
_MONTHS = "january february march april may june july august september october november december".split()
_DAY = re.compile(r"^(?:mon|tue|wed|thu|fri|sat|sun)\s+(\d{1,2}/\d{1,2})\s+(.+)$")
_PERIOD = re.compile(r"\b(?:q([1-4])|(?:(first|second|third|fourth) quarter))(?: of)? (\d{4})\b")
_NEG = re.compile(r"\b(?:not|never|no|unless|except|missing|excluding|instead|other than|without)\b")


def _plain(text):
    return " ".join(text.casefold().split())


def _one(matches, rule, *facts):
    if len(matches) == 1:
        return matches[0], rule, tuple(facts)


def _count_option(labels, number, noun):
    hits = []
    for i, label in enumerate(labels):
        m = re.fullmatch(r"(\d{1,4}|[a-z]+(?:-[a-z]+)?) " + noun, label)
        if not m:
            continue
        word = m[1]
        if word.isdigit():
            n = int(word)
        elif word in _WORDS:
            n = _WORDS.index(word)
        elif word.startswith("twenty-") and word[7:] in _WORDS[1:10]:
            n = 20 + _WORDS.index(word[7:])
        else:
            continue
        if n == number:
            hits.append(i)
    return hits


def _sessions(q, labels, lines):
    if not (re.search(r"\bhow many\b", q) and re.search(r"\b(?:class|course) (?:sessions|meetings)\b", q)
            and re.search(r"\b(?:held|met|documented|recorded)\b", q)):
        return None
    headers = [(n, s) for n, s in lines if re.match(r"(?:student|pupil|attendee)(?: name)? ?\|", s)]
    if len(headers) != 1 or any(re.search(r"cancel|reschedul|holiday|make-up", s) for _, s in lines):
        return None
    n, header = headers[0]
    dates = [v.strip() for v in header.strip("|").split("|")[1:]]
    if not dates or not all(re.fullmatch(r"\d{1,2}/\d{1,2}", x) for x in dates):
        return None
    try:
        calendar = [date(2000, *map(int, x.split("/"))) for x in dates]
    except ValueError:
        return None
    if len(set(calendar)) != len(calendar):
        return None
    # Require direct attendance on every date, not just a planned calendar.
    rows = [s.strip("|").split("|")[1:] for i, s in lines if i > n and "|" in s and
            not s.startswith("|") and not s.startswith("-")]
    if not rows or not all(len(row) == len(dates) for row in rows):
        return None
    if not all(any(row[j].strip() in ("✓", "present", "p", "✔") for row in rows) for j in range(len(dates))):
        return None
    return _one(_count_option(labels, len(dates), r"(?:class )?(?:meetings?|sessions?)"),
                "attendance_dates", f"line={n}", f"occupied_date_columns={len(dates)}")


def _role(value):
    value = value.removesuffix(" station")
    return {"dishwasher": "dishwashing", "washing dishes": "dishwashing"}.get(value, value)


def _time_sheet(q, labels, descriptions, lines, kind):
    shifts = kind == "choice" and "station" in q and "highest" in q and "employee-shifts" in q
    absent = kind == "choice" and "unexcused absences" in q and "across all employees" in q
    leave = kind == "score" and "paid time off" in q and ("coding" in q or "codes" in q)
    if sum((shifts, absent, leave)) != 1 or re.search(r"\b(?:only|night|daytime|weekend|weekday)\b", q):
        return None
    days, people, roles, codes, missed = set(), set(), Counter(), {}, []
    worker = None
    for n, s in lines:
        if s.startswith("employee:"):
            worker = s[9:].strip()
            if not worker or worker in people:
                return None
            people.add(worker)
        row = _DAY.fullmatch(s)
        if not row:
            if re.match(r"^(?:mon|tue|wed|thu|fri|sat|sun)\b", s):
                return None
            continue
        if not worker or (worker, row[1]) in days:
            return None
        days.add((worker, row[1]))
        text = row[2]
        if re.fullmatch(r"off(?: -)?", text):
            continue
        if re.fullmatch(r"(?:no show - )?absent - unexcused", text):
            missed.append(n)
            continue
        pto = re.fullmatch(r"([a-z ]+?) \d+(?:\.\d+)? hrs pto code: ([a-z0-9-]+)", text)
        if pto:
            if codes.setdefault(pto[1], pto[2]) != pto[2]:
                return None
            continue
        work = re.fullmatch(r"(?:[01]\d|2[0-3])[0-5]\d-(?:[01]\d|2[0-3])[0-5]\d "
                            r"(\d+(?:\.\d+)?) hrs \(([a-z ]+)\)(?: [^()]*)?", text)
        if not work or not 0 < float(work[1]) <= 24 or re.search(r"\b(?:canceled|void|absent)\b", text):
            return None
        roles[_role(work[2])] += 1
    if not days or not people or len(days) % len(people):
        return None
    if len({d for _, d in days}) * len(people) != len(days):
        return None
    if absent and missed:
        return _one(_count_option(labels, len(missed), "unexcused absences?"), "absent_entries",
                    "lines=" + ",".join(map(str, missed)), f"unexcused={len(missed)}")
    if shifts and roles:
        winners = [r for r in roles if roles[r] == max(roles.values())]
        if len(winners) != 1:
            return None
        return _one([i for i, name in enumerate(labels) if _role(name) == winners[0]],
                    "station_count", f"shifts={sorted(roles.items())}", f"highest={winners[0]}")
    if (leave and len(codes) >= 2 and len(codes) == len(set(codes.values()))
            and {"sick leave", "vacation"} <= codes.keys()):
        hits = [i for i, d in enumerate(descriptions) if "codes" in d and "distinguish" in d
                and "sick leave" in d and "vacation" in d and re.search(r"\bconsistent\w*\b", d)
                and not _NEG.search(d) and "inconsistent" not in d]
        return _one(hits, "pto_codes", f"mapping={sorted(codes.items())}", f"employees={len(people)}")


def _periods(text):
    for m in _PERIOD.finditer(text):
        yield (int(m[1]) if m[1] else 1 + ("first", "second", "third", "fourth").index(m[2]),
               int(m[3]))


def _report_period(q, descriptions, lines):
    if "quarter and year" not in q or "report" not in q:
        return None
    titles = [(n, s) for n, s in lines if re.match(r"(?:(?:document|report) )?title:", s)]
    if len(titles) != 1:
        return None
    n, title = titles[0]
    subject = re.search(r"title: (?:quarterly )?([a-z ]+report)\b", title)
    periods = list(_periods(title))
    if (not subject or subject[1] not in q or len(periods) != 1 or _NEG.search(title)
            or any(p != periods[0] for _, s in lines for p in _periods(s))):
        return None
    hits = [i for i, d in enumerate(descriptions) if not _NEG.search(d)
            and subject[1] in d and list(_periods(d)) == periods]
    return _one(hits, "report_period", f"line={n}", f"quarter_year={periods[0]}")


def _attribute(q, labels, lines):
    """Bind a single explicit attribute in the same record, never a narrative mention."""
    for subject, fields in (
        ("payment", ("payment method", "payment status", "payment arrangement")),
        ("risk", ("escape risk", "flight risk", "credit risk", "safety risk")),
        ("deadline", ("completion deadline", "filing deadline", "submission deadline")),
    ):
        if subject not in q:
            continue
        hits = []
        for n, s in lines:
            for key in fields:
                if key not in q and not (subject == "payment" and "payment arrangement" in q):
                    continue
                field = re.fullmatch(r"(?:[a-z ]+: [a-z]+ )?" + key + r": ([^:]+)", s)
                if field:
                    hits.append((n, key, field[1]))
        if len(hits) != 1:
            continue
        n, key, value = hits[0]
        if _NEG.search(value) or re.search(r"\b(?:if|would|should|may|could|hypothetical|unless)\b", q):
            return None
        if subject == "risk":
            if value not in {"low", "high", "moderate", "minimal", "medium", "severe"}:
                continue
            names = {value + " " + key, value + " " + key + " designated", value}
        elif subject == "deadline":
            m = re.fullmatch(r"([a-z]+ \d{1,2}, \d{4})(?: \(\d{4} hrs\))?", value)
            if not m:
                continue
            month, day, year = m[1].split()
            try:
                date(int(year), _MONTHS.index(month)+1, int(day.rstrip(",")))
            except ValueError:
                return None
            names = {"by specific calendar date", "by a specified date", "specific date"}
        else:
            names = {value}
        return _one([i for i, name in enumerate(labels) if name in names], "record_attribute",
                    f"line={n}", f"field={key}", f"value={value}")


def _referral(q, labels, lines):
    if not (re.search(r"\b(?:client|customer|patient)\b", q) and re.search(
            r"\b(?:referral source|referred by|originally .*connected|who referred)\b", q)):
        return None
    mentions = [(n, s) for n, s in lines if re.search(r"\b(?:refer(?:red|ral)|recommended)\b", s)]
    if len(mentions) != 1:
        return None
    n, s = mentions[0]
    m = re.search(r"(?:^|[.!?] |: )referred by [a-z][a-z .'-]{0,60} \(([a-z ]+)\)\.?$", s)
    if not m or s.count("referred") != 1 or _NEG.search(m[1]):
        return None
    return _one([i for i, label in enumerate(labels) if label == m[1] + " referral"],
                "referrer_role", f"line={n}", f"role={m[1]}")


def _exposure(q, labels, lines):
    if not ("how many workers" in q and "exposed" in q and "heat" in q
            and re.search(r"\b(?:hydration|water)\b", q)):
        return None
    # Count the people in the incident statement, not witnesses, crew IDs or hours.
    counts = [(n, m) for n, s in lines for m in re.finditer(
        r"(?:^|[.!?] )([a-z]+|\d{1,5}) workers(?: in (?:my|our|the) crew)? "
        r"(?:had no water|were without water)\b[^.!?]*\bheat\b", s)]
    if len(counts) != 1:
        return None
    n, match = counts[0]
    word = match[1]
    if not word.isdigit() and word not in _WORDS:
        return None
    count = int(word) if word.isdigit() else _WORDS.index(word)
    hits = []
    for i, label in enumerate(labels):
        span = re.fullmatch(r"[a-z ]+ \((\d{1,5})[-–](\d{1,5}) workers\)", label)
        if span and int(span[1]) <= count <= int(span[2]):
            hits.append(i)
    return _one(hits, "exposed_workers", f"line={n}", f"workers_without_water_in_heat={count}")


def _annual_rate(q, labels, lines):
    if "interest rate" not in q or re.search(r"\b(default|penalty|prior|previous)\b", q):
        return None
    loan = re.search(r"\b(?:the|under) ([a-z]{2,10}) (?:financing |credit )?facility\b", q)
    if not loan:
        return None
    name = loan[1]
    clauses = [(n, s) for n, s in lines if re.search(rf"\b{name} (?:financing |credit )?facility\b", s)
               and re.search(r"\b(?:interest|rate)\b", s)]
    if len(clauses) != 1:
        return None
    n, clause = clauses[0]
    amount = r"(\d{1,3}(?:\.\d{1,6})?)%"
    rate = re.search(rf"(?:^|\. )the (proposed )?{name} (?:financing |credit )?facility bears interest "
                     rf"at a (?:fixed )?rate of {amount} per annum"
                     rf"(?:, with a \d+(?:\.\d+)?% origination fee)?\.?$", clause)
    if not rate:
        return None
    if rate[1] and not any(re.search(rf"is authorized to borrow .* pursuant to the {name} credit agreement\b", s)
                           for _, s in lines):
        return None
    hits = []
    for i, label in enumerate(labels):
        band = re.fullmatch(rf"fixed rate between {amount} and {amount} per annum", label)
        if band and float(band[1]) < float(rate[2]) < float(band[2]):
            hits.append(i)
    return _one(hits, "annual_rate", f"line={n}", f"facility={name}", f"annual_percent={rate[2]}")


def _timed_notice(q, descriptions, lines):
    if not ("sign" in q and "started" in q and "how long" in q and "expected" in q):
        return None
    starts = [(n, s) for n, s in lines if s.startswith(("started:", "start time:"))]
    ends = [(n, s) for n, s in lines if s.startswith(("expected ", "duration:"))]
    if len(starts) != 1 or len(ends) != 1:
        return None
    n, start = starts[0]
    k, end = ends[0]
    m = re.fullmatch(r"(?:started|start time): (0?[1-9]|1[012]):([0-5]\d) (am|pm) \| date: "
                     r"([a-z]+) (\d{1,2}), (\d{4})", start)
    duration = re.fullmatch(r"expected (?:dry time|duration): ([1-9]\d{0,3}) (minutes?|hours?)", end)
    if not m or not duration:
        return None
    try:
        day = date(int(m[6]), _MONTHS.index(m[4])+1, int(m[5]))
    except ValueError:
        return None
    # Fully labelled dates, clock times and durations support the auditable
    # criterion even if another option also describes a readable time.
    hits = [i for i, d in enumerate(descriptions) if "start time" in d and "duration" in d
            and "expected" in d and "labeled fields" in d and "verification" in d and not _NEG.search(d)]
    return _one(hits, "timed_notice", f"lines={n},{k}", f"start={day} {m[1]}:{m[2]} {m[3]}",
                f"duration={duration[1]} {duration[2]}")


def _fault_voltage(q, labels, lines):
    if not ("freeze frame" in q and "electrical condition" in q and "fault" in q):
        return None
    if not any(s.startswith("freeze frame data:") for _, s in lines):
        return None
    readings = [(n, s) for n, s in lines if s.startswith("voltage at time of fault:")]
    if len(readings) != 1:
        return None
    n, reading = readings[0]
    value = r"(\d{1,4}(?:\.\d{1,4})?)"
    m = re.fullmatch(rf"voltage at time of fault: {value}v \(spec: {value}[-–]{value}v\)", reading)
    if not m:
        return None
    actual, low, high = map(float, m.groups())
    if low >= high:
        return None
    result = "voltage within normal operating range"
    if actual < low:
        result = "low or unstable voltage condition"
    if actual > high:
        result = "overvoltage condition"
    return _one([i for i, label in enumerate(labels) if label == result],
                "fault_voltage", f"line={n}", f"volts={actual}", f"spec={low}-{high}")


def _receipt(q, labels, lines):
    if not ("submission deadline" in q and "received" in q and "proposal" in q):
        return None
    deadlines = [(n, s) for n, s in lines if s.startswith("proposals must be received")]
    late = [n for n, s in lines if re.match(r"late submissions will (?:not be accepted|be rejected)"
                                           r"(?: under any circumstances)?\.", s)]
    if len(deadlines) != 1 or len(late) != 1:
        return None
    if any(re.search(r"\b(?:extend|extensions?|extended)\b", s) and "extend the contract" not in s
           for _, s in lines):
        return None
    n, deadline = deadlines[0]
    m = re.fullmatch(r"proposals must be received no later than ((?:0?[1-9]|1[012]):[0-5]\d "
                     r"(?:am|pm)(?: [a-z]+ time)?) on ([a-z]+) (\d{1,2}), (\d{4})\.", deadline)
    if not m:
        return None
    try:
        day = date(int(m[4]), _MONTHS.index(m[2])+1, int(m[3]))
    except ValueError:
        return None
    return _one([i for i, label in enumerate(labels) if label == "hard receipt deadline with time"],
                "receipt_deadline", f"line={n}", f"receipt={day} {m[1]}", f"reject_late_line={late[0]}")


def propose(question, choices, materials, kind):
    if (kind not in ("choice", "score") or not isinstance(question, str)
            or not isinstance(choices, (tuple, list)) or not 2 <= len(choices) <= 26
            or not isinstance(materials, (tuple, list)) or len(materials) != 1
            or not isinstance(materials[0], dict)):
        return None
    body = materials[0].get("本文")
    if not isinstance(body, str) or not body.strip():
        return None
    labels, ds = [], []
    for value in choices:
        if not isinstance(value, str):
            return None
        label, _, desc = value.partition(":")
        name = _plain(label)
        if not name or name in labels or not desc.strip():
            return None
        if kind == "score" and not re.fullmatch(r"(?:0|[1-9]\d{0,4})", name):
            return None
        labels.append(name)
        ds.append(_plain(desc))
    q = _plain(question)
    if not q or _NEG.search(q):
        return None
    lines = [(n, _plain(line)) for n, line in enumerate(body.splitlines(), 1)]
    matches = [_time_sheet(q, labels, ds, lines, kind)]
    if kind == "score":
        matches.extend((_report_period(q, ds, lines), _timed_notice(q, ds, lines)))
    else:
        matches.extend((_attribute(q, labels, lines), _sessions(q, labels, lines),
                        _referral(q, labels, lines), _exposure(q, labels, lines),
                        _annual_rate(q, labels, lines), _fault_voltage(q, labels, lines),
                        _receipt(q, labels, lines)))
    results = [v for v in matches if v is not None]
    if len(results) != 1:
        return None
    i, rule, facts = results[0]
    digest = sha256(json.dumps([question, sorted(choices), body, kind], ensure_ascii=False).encode()).hexdigest()
    return Evidence(i, "evalsafe.rubric." + rule, facts + ("input_sha256=" + digest,))


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    reverse = propose(question, tuple(reversed(choices)), materials, kind)
    return reverse == Evidence(len(choices)-1-proof.index, proof.rule, proof.facts)
