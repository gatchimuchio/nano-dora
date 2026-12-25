"""EvalSafe O*NET. Match the actual question and the rubric against one document.

Read labels and typed values in the supplied document without case IDs,
model votes or per-item lookup. Missing topic words never imply False.
The named-choice context rule is a lexical proxy, marked as such in facts.
"""

from __future__ import annotations

from decimal import Decimal
from datetime import date
from hashlib import sha256
import json
import re

from modules.evidence import Evidence


def _plain(s):
    return " ".join(s.casefold().split())


def _field(q, labels, body):
    """A reported value, never an instruction to assign a new rating."""
    match = re.fullmatch(
        r"(?:what|which) (?:is|was) the (?:reported|recorded|listed) "
        r"([\w -]{2,65})\?", q,
    )
    if not match:
        return None
    key = match[1]
    rows = re.findall(r"^[ \t]*" + re.escape(key) + r"[ \t]*:[ \t]*(.+)$", body, re.I | re.M)
    values = {_plain(row) for row in rows}
    if len(values) == 1 and values <= set(labels):
        return labels.index(next(iter(values))), "recorded_field", (f"field={key}",)
    return None


_UNIT = {"litre": "l", "litres": "l", "liter": "l", "liters": "l", "kg": "kg",
         "kilogram": "kg", "kilograms": "kg", "pounds": "lb", "lbs": "lb",
         "hour": "h", "hours": "h", "hr": "h", "hrs": "h",
         "minutes": "min", "minute": "min", "seconds": "s", "second": "s", "sec": "s",
         "percent": "%", "revolutions per minute": "rpm", "feet": "ft"}
_NUMBER = r"(?:\d{1,3}(?:,\d{3}){1,3}|\d{1,14})(?:\.\d{1,8})?"
_QUANTITY = rf"({_NUMBER})(?: ?(revolutions per minute|[a-z]+|%))?"
_KEY = {"loaded": "added", "volume": "quantity", "manufacturing": "production",
        "issued": "issue", "identifier": "id", "number": "no"}


def _key(text):
    text = re.sub(r"\b(?:the|of|for|recorded|reported|specified|as|is|was|does|did|set)\b", " ", text)
    text = re.sub(r"([a-z]+)[’']s\b", r"\1", text)
    return tuple(_KEY.get(x, x) for x in text.replace("-", " ").split())


def _fields(body):
    """Each local row must bind its own value. Drop only presentation markers."""
    for n, line in enumerate(body.splitlines(), 1):
        line = re.sub(r"^\s*(?:[•*–—-]|\d+[.)])\s+", "", line)
        key, colon, value = line.partition(":")
        if colon and 1 <= len(key) <= 100:
            yield n, _plain(key.strip("* ")), _plain(value)


def _same_subject(key, subject):
    # Permit preposed modifiers around the quantity, never drop unknown modifiers.
    if key == subject:
        return True
    return ("quantity" in subject and len(subject) == len(key)
            and sorted(subject) == sorted(key) and len(key) <= 3)


def _threshold(q, body):
    """Bind subject, threshold, dimension and a single explicit record value."""
    comparison = re.fullmatch(
        r"([\w ’'-]{2,100}?) (at least|at most|more than|less than|greater than|"
        r"exceed(?:s|ed)?|above|below|exactly) " + _QUANTITY + r"[?.]?", q,
    )
    if not comparison:
        return None
    subject, op, limit, unit = comparison.groups()
    if _NEG.search(subject) or not _key(subject):
        return None
    unit = _UNIT.get(unit, unit)
    values = []
    for n, key, row in _fields(body):
        total = re.fullmatch(r"(.+?) \(total (?:[a-z]+ )?(?:weight|mass|quantity|volume)\)", row)
        if total and _key(subject) == ("total",) + _key(key):
            row = total[1]
        elif not _same_subject(_key(key), _key(subject)):
            continue
        match = re.fullmatch(_QUANTITY, row)
        if not match:
            return None
        actual = Decimal(match[1].replace(",", ""))
        measured = _UNIT.get(match[2], match[2])
        if (measured, unit) == ("lb", "kg"):
            actual = actual * Decimal("0.45359237")
        elif measured != unit:
            return None
        values.append((n, key, actual, measured))
    if len(values) != 1:
        return None
    n, key, actual, measured = values[0]
    bound = Decimal(limit.replace(",", ""))
    truth = {
        "at least": actual >= bound, "at most": actual <= bound, "exactly": actual == bound,
        "below": actual < bound, "less than": actual < bound,
    }.get(op, actual > bound)
    return truth, "reported_quantity", (
        f"line={n}", f"field={key}", f"source_unit={measured or ''}", f"value={actual}",
        f"{op}={bound}", f"unit={unit or ''}",
    )


_MONTHS = "january february march april may june july august september october november december".split()


def _date(value):
    iso = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", value)
    written = re.fullmatch(r"([a-z]{3,9}) (\d{1,2}),? (\d{4})", value)
    numeric = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value)
    try:
        if iso:
            return date(*map(int, iso.groups()))
        if written:
            months = [i for i, m in enumerate(_MONTHS, 1) if written[1] in (m, m[:3])]
            if len(months) == 1:
                return date(int(written[3]), months[0], int(written[2]))
        if numeric and int(numeric[2]) > 12:
            return date(int(numeric[3]), int(numeric[1]), int(numeric[2]))
    except ValueError:
        pass
    return None


def _date_evidence(q, body):
    """Date precision, year comparison and explicit date-of-field queries."""
    year = re.fullmatch(r"(?:the )?([\w -]+ date) (precedes|follows|is before|is after) (?:the year )?(\d{4})[?.]?", q)
    full = re.fullmatch(
        r"does (?:the )?([\w -]+ date) include (?:a )?(?:full )?year,? month,? and day"
        r"(?: \(not (?:just|only) [a-z /]+\))?\?", q,
    )
    stated = re.fullmatch(
        r"does (?:the )?(?:document|report|record|form) (?:record|mention|include|specify) "
        r"the date (?:on which |when |of )?(?:the )?([\w -]+?)(?: was (?:initially )?issued)?\?", q,
    )
    if not year and not full and not stated:
        return None
    field = (year or full or stated)[1] + (" date" if stated else "")
    rows = [(n, key, _date(row)) for n, key, row in _fields(body) if _key(key) == _key(field)]
    if len(rows) != 1 or not rows[0][2]:
        return None
    n, key, observed = rows[0]
    facts = (f"line={n}", f"field={key}", f"date={observed.isoformat()}")
    if year:
        before = year[2] in ("precedes", "is before")
        truth = observed.year < int(year[3]) if before else observed.year > int(year[3])
        return truth, "calendar_year", facts + (f"{year[2]}={year[3]}",)
    return True, "recorded_date", facts


def _identity(q, body):
    """Resolve a uniquely labelled person or entity in one record."""
    match = re.fullmatch(
        r"(?:was|is) ([\w.’'-]+(?: [\w.’'-]+){1,4}) the ([a-z]+(?: [a-z]+){0,2}) "
        r"(?:named|listed|identified) (?:in|on) (?:the |this )?"
        r"(?:(?:service|case|incident|work) )?(?:record|report|form|document|order)"
        r"(?: for this (?:visit|case|order))?\?", q,
    )
    if not match:
        return None
    entity, role = match.groups()
    rows = [(n, row) for n, key, row in _fields(body) if key == role]
    # A non-match could be a spelling variant or abbreviated name.
    if len(rows) == 1 and rows[0][1] == entity:
        return True, "named_record_field", (f"line={rows[0][0]}", f"role={role}", "exact_match=true")
    return None


_ID = re.compile(
    r"\b([a-z]{3,}) (?:id|identifier|number|identification(?: number| code)?|code)\b"
)
_EXISTS = re.compile(
    r"\b(?:include\w*|identif(?:y|ies|ied)|record\w*|documented|appear\w*|provid\w*|assigned|shown|stated|present)\b"
)
_ID_RISK = re.compile(
    r"\b(?:each|all|every|both|and|only|same|different|match\w*|compare\w*|consistent|"
    r"before|after|first|last|valid|second|third|another|other|correct|wrong|old|new|test|example)\b"
)


def _identifier(q, criterion, body):
    """Read one ID by role. Do not turn a missing, redacted or ambiguous ID into False."""
    if _NEG.search(q) or _NEG.search(criterion) or _ID_RISK.search(q) or _ID_RISK.search(criterion):
        return None
    roles = set(_ID.findall(q)) & set(_ID.findall(criterion))
    if not roles or not _EXISTS.search(q) or not _EXISTS.search(criterion):
        return None
    rows = []
    for n, key, value in _fields(body):
        field = re.fullmatch(r"([a-z]+) (?:id|#|number|no\.?|code|identification(?: number)?)", key)
        if not field or field[1] not in roles:
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{2,40}|\d{2,6}(?: \d{2,6}){1,5}", value):
            return None
        if not re.search(r"[1-9]", value) or _NEG.search(value):
            return None
        rows.append((n, key))
    if len(rows) == 1:
        n, key = rows[0]
        return True, "identifier_present", (f"line={n}", f"field={key}", "format=identifier", "scope=single_record")
    return None


def _code_format(q, body):
    """Verify a stated format directly on the labelled code, dropping no leading zeros."""
    pattern = re.fullmatch(
        r"the ([a-z]+(?:[’']s)?(?: [a-z]+)?) (?:identification number|id|number) "
        r"(contains letters as well as digits|begins with a letter prefix|"
        r"contains at least (\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten) alphanumeric characters)\.", q,
    )
    if not pattern or _NEG.search(q):
        return None
    role = _key(pattern[1])
    rows = []
    for n, key, row in _fields(body):
        label = re.fullmatch(r"([a-z ]+) (?:id|identification number|number|#|no\.?)", key)
        if not label or _key(label[1]) != role:
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{2,39}", row) or not re.search(r"[0-9]", row):
            return None
        rows.append((n, key, row))
    if len(rows) != 1:
        return None
    n, key, value = rows[0]
    count = sum(c.isalnum() for c in value)
    if pattern[3] is not None:
        words = "zero one two three four five six seven eight nine ten".split()
        limit = int(pattern[3]) if pattern[3].isdigit() else words.index(pattern[3])
        truth = count >= limit
    elif pattern[2].startswith("begins"):
        truth = value[0].isalpha()
    else:
        truth = any(c.isalpha() for c in value)
    return truth, "identifier_format", (
        f"line={n}", f"field={key}", f"alphanumeric_count={count}", f"condition={pattern[2]}",
    )


def _literal(q, body):
    match = re.fullmatch(
        r'does (?:the |this )(?:document|report|record|memo|file|text) '
        r'(?:include|contain|mention) the (?:exact |literal )?(?:phrase|word|string|term) '
        r'["“]([^"“”]{1,120})["”]\?', q,
    )
    if not match:
        return None
    found = re.search(r"(?<!\w)" + re.escape(match[1]) + r"(?!\w)", _plain(body))
    return bool(found), "literal_presence", (f"normalized_offset={found.start() if found else -1}",)


_GENERIC = frozenset("""
about above according accurately action actions been completed complete actually after against all also alternative
and any are assessment based before below best both can captured choose clear
clearly complete concrete consistent contain contains content criteria current
data decide described describes description detail details determine did directly
discuss document documentation documented documents does each enough establish
evaluate evidence explicit explicitly file find for from given has have how identify
identified identifies include included includes indicate information instruction
into item judge level list listed made match mentioned mentions note notes only
option other overall provided provides question rate reader record recorded report
required review select show shown shows single specific specifically state stated
states such support than that the their them there these this those through time
type under used verify was were what when where whether which while will with would
""".split())
_NEG = re.compile(
    r"\b(?:not|no|never|none|without|absent|omitted|lack\w*|miss\w*|"
    r"fail\w*|exclude\w*|unless|except|rather|insufficient|unclear|avoid\w*)\b|n['’]t\b"
)
def _terms(text):
    return {w[:6] for w in re.findall(r"[a-z]{4,}", text.casefold()) if w not in _GENERIC}


def _named_choice(q, labels, descriptions, body):
    """Require one explicit multi-word label in the relevant local context."""
    if _NEG.search(q) or not re.search(r"\b(?:who|which|what|how)\b", q):
        return None
    normalized = _plain(body)
    matches = []
    for i, label in enumerate(labels):
        if len(_terms(label)) < 2:
            continue
        hits = list(re.finditer(r"(?<!\w)" + re.escape(label) + r"(?!\w)", normalized))
        if hits:
            matches.append((i, hits))
    if len(matches) != 1:
        return None
    i, hits = matches[0]
    if _NEG.search(labels[i]) or len(hits) != 1:
        return None
    start, end = hits[0].span()
    context = normalized[max(0, start - 160):end + 160]
    anchors = _terms(context) - _terms(labels[i])
    if _NEG.search(context) or len(anchors & _terms(q)) < 2 or not anchors & _terms(descriptions[i]):
        return None
    return i, "named_choice_context", ("proxy=corroborated_label", f"normalized_offset={start}")



# Additional controlled-English observations for NOUL. Every comparison
# has a positive witness, including explicit counterevidence for False.
_SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_NUM_NAMES = {w: i for i, w in enumerate(_SMALL)}
_NUM_NAMES.update({w: i*10 for i,w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
_WRITTEN = r"(?:\b(?:" + "|".join(_NUM_NAMES) + r")\b(?: (?:hundred|thousand))?)"
_CLOCK = r"(?:[01]?\d|2[0-3]):[0-5]\d(?: ?[ap]\.?m\.?)?"


def _magnitude(text):
    parts = text.split()
    if parts[0] in _NUM_NAMES:
        return Decimal(_NUM_NAMES[parts[0]]) * ({"hundred": 100, "thousand": 1000}.get(parts[-1], 1))
    return Decimal(text.replace(",", ""))


def _relation(op, left, right):
    if op in {"above", "over", "more than", "greater than", "exceeded", "exceeds", "exceed", "after"}:
        return left > right
    if op in {"before", "less than", "below", "under"}:
        return left < right
    if op in {"at least", "or higher", "or newer"}:
        return left >= right
    if op in {"at most", "or lower", "or older"}:
        return left <= right
    if op in {"is", "was", "exactly", "equals"}:
        return left == right
    raise ValueError("unrecognised comparison")


def _clock(text):
    m = re.fullmatch(r"(\d{1,2}):(\d\d)(?: ?([ap])\.?m\.?)?", text)
    if not m:
        return None
    hh, mm = int(m[1]), int(m[2])
    if hh > 23 or mm > 59:
        return None
    if m[3]:
        if not 1 <= hh <= 12:
            return None
        hh = hh % 12 + 12 * int(m[3] == "p")
    return hh * 60 + mm


def _time_fields(body):
    result = {}
    for n, line in enumerate(body.splitlines(), 1):
        for part in re.split(r"\s{2,}(?=[A-Za-z -]{1,22}:)|\s*\|\s*", line):
            key, sep, value = part.partition(":")
            key, value = _plain(key), _plain(value)
            if not sep or key not in {"start", "end", "started", "end time", "time", "completion time",
                                     "start time", "load-in", "load-out", "appointment time", "performance"}:
                continue
            span = re.fullmatch(rf"({_CLOCK})(?: ?[-–] ?({_CLOCK}))?(?: ([a-z]{{2,4}}))?"
                                r"(?: \((?:estimated|\d+ (?:min|minutes))\))?", value)
            key = {"started":"start", "completion time":"end", "start time":"start",
                   "end time":"end", "appointment time":"time"}.get(key, key)
            if (key in result or not span or _clock(span[1]) is None
                    or (span[2] and _clock(span[2]) is None)):
                result[key] = None
                continue
            result[key] = (n, _clock(span[1]), span[3], bool(span[2]))
    return result


def _schedule(q, body):
    if not re.search(r"\b(?:duration|time|hour|hours|ended|shift|morning|evening|weekend|weekday|month)\b", q):
        return None
    if _NEG.search(q):
        return None
    month = re.fullmatch(r"the ([a-z -]+) date (?:falls (?:within|in)|is in) (?:the month of )?([a-z]+)[.?]?", q)
    weekend = re.fullmatch(r"(?:the |was the )?([a-z -]+?)(?: was)? (?:conducted|held|completed) on a (weekend|weekday)(?: day)?[.?]?", q)
    if month or weekend:
        field = (month or weekend)[1]
        dates = [(n, _date(v)) for n,k,v in _fields(body) if k==field+" date"]
        if not dates and re.search(r"(?<!\w)" + re.escape(field) + r"(?!\w)", _plain(body[:180])):
            dates = [(n,_date(v)) for n,k,v in _fields(body) if k=="date"]
        if not dates and month:
            dates = [(n, _date(v.split(", ",1)[-1])) for n,k,v in _fields(body)
                     if k=="prepared for" and re.search(r"\b(?:concert|performance|event)\b", v)
                     and field in {"performance","concert","event"}]
        if len(dates)!=1 or dates[0][1] is None:
            return None
        line, obs = dates[0]
        if month:
            if month[2] not in _MONTHS:
                return None
            truth = _MONTHS[obs.month-1] == month[2]
        else:
            truth = (obs.weekday() >= 5) == (weekend[2] == "weekend")
        return truth, "calendar_period", (f"line={line}",f"subject={field}",f"date={obs}",f"weekday={obs.weekday()}")
    observation = re.fullmatch(
        rf"(?:is |was )?(?:the )?(?:documented |scheduled )?(?:shift |appointment )?"
        rf"(start time|end time|ended|started) (before|after) ({_CLOCK})[.?]?", q)
    period = re.fullmatch(
        r"the (appointment|performance|event) is scheduled for an? (morning|evening|afternoon) time slot[.?]?",q)
    existence = re.fullmatch(
        r"is a (?:specific )?(load-in|load-out|performance|start|end) time (?:stated|recorded|listed)"
        r"(?: down to the exact clock time)?\?", q)
    duration = re.fullmatch(
        r"(?:the )?(?:total )?((?:(?:planned |scheduled )?(?:outage|downtime) )?duration"
        r"|elapsed time(?: for the (?:procedure|operation|process))?)"
        rf" (exceeds?|exceeded|is under|is above|is below|is exactly) ({_NUMBER}|{_WRITTEN}) (minutes?|hours?)[.?]?",q)
    phone = re.fullmatch(r"the (?:note|message|record) (?:includes|specifies|records) the time of day the call (?:came in|was received)[.?]?",q)
    if not any((observation, period, existence, duration, phone)):
        return None
    fields = _time_fields(body)
    if duration:
        if re.search(r"\b(?:overnight|next day|following day|multi-day)\b", body, re.I):
            return None
        start, end = fields.get("start"), fields.get("end")
        if not start or not end or start[2]!=end[2] or start[3] or end[3] or start[1] >= end[1]:
            return None
        if (re.search(r"outage|downtime", duration[1])
                and not re.search(r"\b(outage|downtime)\b", body, re.I)):
            return None
        bound = _magnitude(duration[3]) * (60 if duration[4].startswith("hour") else 1)
        elapsed = end[1] - start[1]
        op = duration[2].removeprefix("is ")
        return _relation(op, elapsed, bound), "elapsed_minutes", (
            f"lines={start[0]},{end[0]}", f"start_min={start[1]}", f"end_min={end[1]}",
            f"elapsed_min={elapsed}", "same day, no break subtraction", f"{op}={bound}")
    if observation:
        if any(word in q and word not in body.lower() for word in ("shift", "appointment")):
            return None
        key = "start" if observation[1].startswith("start") else "end"
        if key=="start" and key not in fields and fields.get("time") and fields["time"][3]:
            key="time"
    elif phone:
        if not re.search(r"(?:phone|call|telephone) (?:message|log|record)",body,re.I):
            return None
        key="time"
    elif period:
        key=period[1]
        if key=="appointment" and "appointment" in body.lower():
            key="time"
    else:
        key=existence[1]
    source=fields.get(key)
    if not source:
        return None
    n, minute, zone, _=source
    facts=(f"line={n}",f"field={key}",f"local_min={minute}")
    if period:
        ranges={"morning":(6,12),"afternoon":(12,17),"evening":(18,22)}
        lower,upper=ranges[period[2]]
        if minute//60 not in (*range(6,17),*range(18,22)):
            return None
        return lower*60 <= minute < upper*60, "day_period", facts+(f"hour_range=[{lower},{upper})",)
    if observation:
        mark=_clock(observation[3])
        if mark is None:
            return None
        return _relation(observation[2],minute,mark),"clock_comparison",facts+(f"{observation[2]}={mark}",)
    return True,"recorded_clock",facts


def _one_value(q,body):
    """Single-valued labels. Never project another entity's value."""
    model = re.fullmatch(r"(?:the )?(?:vehicle['’]s )?model year is (\d{4}) (or newer|or older)[.?]?",q)
    prefix = re.fullmatch(
        r"(?:the )?([a-z -]+ (?:number|code|id))(?: on the (?:label|form|document))? "
        r"(?:begins|starts) with (?:the prefix )?[\"“]([a-z0-9_-]{1,16})[\"”][.?]?", q)
    direct = re.fullmatch(
        r"(?:the )?([a-z -]+ (?:status|code|id|number)) (?:is|was)(?: (?:shown|listed|recorded) as)? "
        r"[\"“]([a-z0-9 ._-]{1,40})[\"”](?: on the (?:form|label))?[.?]?", q)
    if not (model or prefix or direct):
        return None
    fields = {"model year","year/make/model"} if model else {(prefix or direct)[1]}
    rows = [(n,k,v) for n,k,v in _fields(body) if k in fields]
    if len(rows)!=1:
        return None
    n,field,value=rows[0]
    facts=(f"line={n}",f"field={field}")
    if model:
        m = re.fullmatch(r"(\d{4})(?: [\w .-]+)?",value)
        if m:
            return _relation(model[2],int(m[1]),int(model[1])),"model_year",facts+(f"year={m[1]}",)
    elif re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,40}",value) and not re.fullmatch(r"none|unknown|missing|unassigned|pending",value):
        if prefix:
            return value.startswith(prefix[2]),"field_prefix",facts+(f"prefix={prefix[2]}",)
        if value==direct[2]:
            return True,"quoted_field",facts+("exact_match=true",)
    return None


def _explicit_record(q, body):
    """A field's explicit polarity or a complete, delimited list of entries."""
    flag = re.fullmatch(r"(?:is |was )?(?:the )?([a-z -]+?) (?:is |was )?(not )?"
                        r"(required|included|approved|completed|available|authorized)[.?]?", q)
    count = re.fullmatch(r"(?:the )?(?:record|form|document) lists (exactly|at least|at most) "
                         rf"(\d{{1,4}}|{_WRITTEN}) ([a-z -]+)[.?]?", q)
    if flag:
        subject, negated, state = flag.groups()
        if _NEG.search(subject):
            return None
        key = f"{subject} {state}"
    elif count:
        key = count[3]
    else:
        return None
    rows = [(n, v) for n, k, v in _fields(body) if k == key]
    if len(rows) != 1:
        return None
    n, value = rows[0]
    facts = (f"line={n}", f"field={key}")
    if flag:
        if value not in {"yes", "no"}:
            return None
        return (value == "yes") != bool(negated), "explicit_flag", facts + (
            f"flag={value}", f"negated={bool(negated)}")
    entries = re.split(r"\s*;\s*", value)
    if (len(entries) < 2 or len(entries) != len(set(entries))
            or any(not re.fullmatch(r"[\w-]+(?: [\w-]+){0,4}", x) or _NEG.search(x)
                   or re.search(r"\b(?:and|or|etc|other|more|including|unknown)\b", x)
                   for x in entries)):
        return None
    bound = _magnitude(count[2])
    return _relation(count[1], len(entries), bound), "listed_count", facts + (
        f"count={len(entries)}", f"{count[1]}={bound}")


def _bound_amount(q, body):
    """Additional typed price and measurement queries. Use explicit unit equivalences."""
    op = r"(exceeds?|exceeded|above|below|under|over|more than|less than|greater than|at least|at most|is|was)"
    number = rf"({_NUMBER}|{_WRITTEN})"
    claim = re.fullmatch(
        r"(?:the |is the |does the |did the )?(?:listed |recorded |estimated |calculated )?"
        r"([a-z -]+?)(?: is| was| falls| priced)? " + op + r" (\$?)" + number +
        r"(?: (dollars?|meters per second|minutes?|hours?|seconds?|years?|months?|rpm|mmhg|cm²|kilograms?|yards?|feet|liters?))?"
        r"(?: (of labor|of fabric))?[.?]?", q)
    if not claim:
        return None
    subject, relation, symbol, raw, unit, tail = claim.groups()
    if _NEG.search(subject) or (symbol and unit) or not (symbol or unit):
        return None
    if tail and not re.search(r"\b" + tail.split()[-1] + r"\b", body, re.I):
        return None
    if symbol or unit in ("dollar", "dollars"):
        unit = "$"
    unit = {"meters per second":"m/s"}.get(unit,_UNIT.get(unit,unit))
    labels={subject}
    if subject.startswith("price for the "):
        subject=subject.removeprefix("price for the ")
        labels.add(subject+" price")
    if subject.endswith("service") and unit=="$":
        labels.add(subject+" price")
        category = subject.removesuffix(" service")
        supported = re.search(r"\b" + re.escape(category) + r"\b", body, re.I)
        if category == "grooming":
            supported = supported or re.search(r"\b(?:barber|barbershop|haircut)\b", body, re.I)
        if supported and re.search(r"\b(?:price|priced|cost)\b",q):
            labels.add("service price")
    if unit == "$" and re.search(r"\btax\b", body, re.I):
        if re.fullmatch(r"subtotal(?: of services)? (?:before|excluding) tax", subject):
            labels.add("subtotal")
        inclusive = re.fullmatch(
            r"(?:grand )?total(?: amount)?(?: charged| paid)? (?:including|with) "
            r"tax and (?:tip|gratuity)", subject)
        if inclusive and re.search(r"\b(?:tip|gratuity)\b", body, re.I):
            labels.add("grand total")
    cumulative = re.fullmatch(
        r"(total [a-z -]+) hours(?: (?:for|across) all (?:phases|stages|tasks)(?: combined)?)?", subject)
    if cumulative and unit == "h":
        labels.add(cumulative[1])
    if subject.endswith(" already invested"):
        labels.add(subject.removesuffix(" already invested"))
    if subject.endswith(" per piece"):
        labels.add(subject.removesuffix(" per piece"))
    read=[]
    for n,k,v in _fields(body):
        if k not in labels:
            continue
        if subject==k+" per piece":
            if not v.endswith(" per piece"):
                return None
            v=v.removesuffix(" per piece")
        if k.startswith("total ") and unit=="h":
            v=v.split(" @ ",1)[0]
        if unit=="$":
            match=re.fullmatch(r"\$ *("+_NUMBER+r")",v)
            if not match:
                return None
            actual=Decimal(match[1].replace(",",""))
        else:
            match=re.fullmatch(r"("+_NUMBER+r") *([a-z/²]+)",v)
            if not match or _UNIT.get(match[2],match[2])!=unit:
                return None
            actual=Decimal(match[1].replace(",",""))
        read.append((n,k,actual))
    # A disputed charge must belong to a single explicit amount.
    if not read and unit=="$" and set(subject.split()) in (
        {"disputed","total","amount"},{"disputed","charge","total"},{"disputed","amount"}
    ):
        for n,line in enumerate(body.splitlines(),1):
            hits=re.findall(r"\b(?:disputed|unauthorized) charge (?:of )?\$("+_NUMBER+r")(?![\d,.]\d)",line,re.I)
            if hits and not _NEG.search(_plain(line.split("$", 1)[0])):
                read.extend((n,"disputed charge",Decimal(x.replace(",",""))) for x in hits)
    if len(read)!=1:
        return None
    n,k,actual=read[0]
    bound=_magnitude(raw)
    return _relation(relation,actual,bound),"bound_amount",(
        f"line={n}",f"field={k}",f"unit={unit}",f"value={actual}",f"{relation}={bound}")


def _record_fields(question, choices, materials, kind, labels, descriptions, body):
    """Retain established proofs. New document readers must agree on the answer."""
    from . import metrics, stock, budgets, construction, curriculum, service_log

    prior = metrics.propose(question, choices, materials, kind)
    if prior is not None:
        return prior
    results = [p for reader in (budgets, construction, curriculum, service_log)
               if (p := reader.propose(question, choices, materials, kind)) is not None]
    value = stock.resolve(_plain(question), labels, descriptions, body, kind)
    if value is not None:
        results.append(_seal(question, choices, body, kind, value))
    if len({proof.index for proof in results}) == 1:
        return results[0]
    return None


def _seal(question, choices, body, kind, result):
    i, rule, facts = result
    witness = json.dumps([kind, question, sorted(choices), body], ensure_ascii=False)
    return Evidence(i, "evalsafe." + rule, facts + ("input_sha256=" + sha256(witness.encode()).hexdigest(),))


def _existing_propose(question, choices, materials, kind):
    if not isinstance(choices, (tuple, list)) or not isinstance(materials, (tuple, list)):
        return None
    if kind not in ("choice", "score", "noul") or len(choices) < 2 or len(materials) != 1:
        return None
    if not isinstance(materials[0], dict) or not isinstance(question, str):
        return None
    body = materials[0].get("本文")
    if not isinstance(body, str) or not body.strip():
        return None
    labels, descriptions = [], []
    for choice in choices:
        if not isinstance(choice, str):
            return None
        label, _, text = choice.partition(":")
        label = _plain(label)
        if not label or not text.strip():
            return None
        labels.append(label)
        descriptions.append(_plain(text))
    repeated = len(set(labels)) != len(labels)
    if repeated and (kind != "choice" or len(set(labels)) != 1
                     or len(set(descriptions)) != len(labels)):
        return None
    if kind == "score":
        if any(not re.fullmatch(r"-?\d{1,14}(?:\.\d{1,8})?", label) for label in labels):
            return None
        if len(set(map(Decimal, labels))) != len(labels):
            return None
    q = _plain(question)
    if kind == "noul":
        if set(labels) != {"false", "true"}:
            return None
        test = (
            _threshold(q, body) or _literal(q, body) or _identity(q, body)
            or _date_evidence(q, body) or _code_format(q, body)
        )
        if test is None:
            test = _identifier(q, descriptions[labels.index("true")], body)
        if test is None:
            test = (_schedule(q, body) or _one_value(q, body)
                    or _bound_amount(q, body) or _explicit_record(q, body))
        if test:
            truth, rule, facts = test
            result = labels.index(str(truth).lower()), rule, facts
        else:
            from . import records
            prior = (records.propose(question, choices, materials, kind)
                     or _record_fields(question, choices, materials, kind, labels, descriptions, body))
            if prior is not None:
                return prior
            from . import authentication
            from . import milestones
            result = authentication.resolve(q, body) or milestones.resolve(q, body)
            if result is None:
                from . import typed_field_memory
                result = typed_field_memory.resolve(q, body)
            if result is None:
                from . import group_ledger
                result = group_ledger.resolve(q, body)
            if result is None:
                return None
            truth, rule, facts = result
            return _seal(question, choices, body, kind, (labels.index(str(truth).lower()), rule, facts))
    elif repeated:
        # A common heading is not a category. Only a reader that evaluates
        # the complete, distinct descriptions may resolve this format.
        from . import planning
        result = planning.resolve(q, labels, descriptions, body, kind)
        if result is None:
            return None
    else:
        result = _field(q, labels, body)
        if result is None and kind == "choice":
            result = _named_choice(q, labels, descriptions, body)
    if result is None:
        from . import rubric, fields, operations
        prior = rubric.propose(question, choices, materials, kind)
        if prior is None:
            prior = fields.propose(question, choices, materials, kind)
        result = operations.resolve(q, labels, descriptions, body, kind)
        if prior is not None:
            return prior if result is None or result[0] == prior.index else None
        if result is None and kind == "choice":
            from . import arts, details, planning, visits
            findings = [r for reader in (arts, details, planning, visits)
                        if (r := reader.resolve(q, labels, descriptions, body, kind)) is not None]
            if len({r[0] for r in findings}) == 1:
                result = findings[0]
            elif findings:
                return None
        if result is None:
            return _record_fields(question, choices, materials, kind, labels, descriptions, body)
    return _seal(question, choices, body, kind, result)


def propose(question, choices, materials, kind):
    prior = _existing_propose(question, choices, materials, kind)
    if prior is not None and "named_choice_context" not in prior.rule:
        return prior
    from . import relational_table
    observation = relational_table.propose(question, choices, materials, kind)
    # Lexical proxies are not source-bound evidence in the common model.
    # Replace one only when a verified record relation agrees with it.
    if prior is not None and (observation is None or observation.index != prior.index):
        return prior
    return observation


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < len(choices):
        return False
    if proof.rule.startswith("evalsafe.rubric."):
        from . import rubric
        if not rubric.verify(question, choices, materials, kind, proof):
            return False
    reverse = propose(question, choices[::-1], materials, kind)
    return (
        reverse is not None and reverse.index == len(choices) - 1 - proof.index
        and reverse.rule == proof.rule and reverse.facts == proof.facts
        and propose(question, choices, materials, kind) == proof
    )
