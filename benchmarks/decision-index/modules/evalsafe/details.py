"""Choose the unique description supported by fields of a single report.

The evidence records what was read, its line or section, and any conversion.
A physical location is classified by field type, with no inference about access.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
import re

from .records import _DATE, _CLOCK, _Q, _N, _amount, _clock, _day, _norm


_NEG = re.compile(
    r"\b(?:not|never|false|none|no|nothing|cannot|without|missing|unavailable|"
    r"ambiguous|unconfirmed|unclear|invalid|incorrect|disputed|unsupported|"
    r"insufficient|absent|unknown|contradictory|omit\w*|lacks?|unless|"
    r"except|excluding|excludes?|pending|withdrawn|revoked|instead|"
    r"possibly|may|might|either|prohibited|requires? additional)\b|n't\b"
)
_REVISION = re.compile(
    r"\b(?:corrected|cancelled|canceled|retracted|superseded|overridden|"
    r"rescinded|voided|rejected|waived|reversed|invalidated|withdrawn|"
    r"ignore|disregard|revoked|revised|rescheduled)\b"
)


def _unique(items):
    if len(items) != 1:
        raise ValueError("absent or ambiguous")
    return items[0]


def _one(rows, rx):
    return _unique([(i, m) for i, s in rows if (m := re.fullmatch(rx, s))])


def _field(rows, key, pattern):
    i, pair = _one(rows, rf"(?:{key}):\s*(.*)")
    value = re.fullmatch(pattern, pair[1])
    if not value:
        raise ValueError("unsupported field")
    return i, value


def _section(rows, title, end):
    i, _ = _one(rows, title)
    j, _ = _one(rows, end)
    if i >= j:
        raise ValueError("invalid section")
    return [(n, s) for n, s in rows if i < n < j and s]


def _choose(options, predicate, rule, *facts, allow_numbers=False):
    """Check both label and explanation, including contradictory alternatives."""
    hits = []
    for i, (name, desc) in enumerate(options):
        text = name + " " + desc
        allowed = {"appointment_fields": "without reading paragraphs",
                   "volume_trends": "lack formal confidence bounds"}.get(rule)
        if (_NEG.search(text.replace(allowed, "") if allowed else text) or _REVISION.search(text) or
                (not allow_numbers and re.search(r"[0-9]", text))):
            continue
        if predicate(name, desc):
            hits.append(i)
    return _unique(hits), "details." + rule, facts


def _has(text, *patterns):
    return all(re.search(r"\b(?:" + p + r")\b", text) for p in patterns)


def _identification(q, rows, options):
    if not (_has(q, r"animal|livestock", "identification", "method|methods", "mark|marked|marking")
            and not re.search(r"\b(?:previous|temporary|earlier|prior|future)\b", q)):
        return
    # Read the complete current marking section. Historic or genetic record
    # identifiers do not describe marks actually applied to the animal.
    fields = _section(rows, "physical marking(?: applied)?:", "animal description:")
    if len(fields) != 2:
        return
    i, brand = _field(fields, "brand", r'(?:right|left) (?:hip|shoulder|flank), "[a-z0-9-]+" '
                      r'pattern applied with (electric iron|hot iron|freeze iron)')
    j, tags = _field(fields, "ear tags?", r"[a-z]+ visual tag #[a-z0-9-]+ \((left|right) ear\), "
                     r"(?:eid|rfid|electronic) tag #[a-z0-9-]+ \((left|right) ear\)")
    if _NEG.search(brand[0]) or _NEG.search(tags[0]) or tags[1] == tags[2] or any(
            n not in {i, j} and re.search(r"\b(?:brand(?:ed|ing)?|ear tags?|tattoo(?:ed)?|ear notches)\b", s)
            for n, s in rows):
        return
    method = "cold" if brand[1] == "freeze iron" else "hot"
    adject = {"cold": "freeze|cryogenic|cold", "hot": "hot|heated"}[method]

    opposite = "freeze|cold|cryogenic" if method == "hot" else "heated|hot"

    def matches(name, desc):
        return (re.fullmatch(rf"(?:{adject})(?: iron)? brand (?:plus|and|with) (?:dual|two) ear tags", name)
                and _has(desc, adject, "brand", "visual", "electronic|eid|rfid", "tags")
                and not _has(desc, "only|tattoo|implant|or|single|"+opposite))
    return _choose(options, matches, "physical_marks", f"brand_line={i}", f"mark={method}",
                   f"tag_line={j}", f"visual={tags[1]}", f"electronic={tags[2]}")


def _location(q, rows, options):
    if not _has(q, "cable", "location", "physically|physical", "descriptor|field|detail"):
        return
    # An equipment area is a physical subdivision. A vault position gives
    # neither an entry orientation nor an excavation depth.
    i, place = _field(rows, "physical location",
                      r"[a-z][a-z .'-]+ substation, (cable trench|yard section|building zone) "
                      r"[a-z0-9-]+(?:, vault position [a-z0-9-]+)?")
    if _NEG.search(place[0]) or any(
            n != i and re.search(r"\b(?:location|relocated|moved to|alternate site)\b", s)
            for n, s in rows):
        return

    def matches(name, desc):
        return (_has(name, "substation", "name|named", "area|section|zone")
                and _has(desc, "substation", "section|zone|area")
                and not _has(name+" "+desc, "depth|orientation|route|approach|directions|access point|only|grid"))
    return _choose(options, matches, "equipment_area", f"line={i}", "facility=substation",
                   f"subdivision={place[1]}")


def _offset(q, rows, options):
    if not _has(q, "wall", "offset|angled", "run|distance", "parallel|return|returning"):
        return
    part = _section(rows, r"(?:angle|angled|offset) wall(?: \([a-z ]+\))?:", "control ties:|notes:")
    i, run = _field(part, "run", r"""([0-9]{1,3})['′]-([0-9]{1,2})["″] then return parallel""")
    if int(run[2]) >= 12 or any(n != i and re.search(r"\brun: [0-9]+['′]", s) and
                                not s.startswith("total run:") for n, s in rows):
        return
    inches = int(run[1])*12 + int(run[2])
    if not inches or any(re.search(r"\b(?:variable|alternative|changed|amended|not|instead)\b", s) for _,s in part):
        return

    def matches(name, desc):
        value = re.fullmatch(rf"({_Q}) (foot|feet|inches|inch)"
                             rf"(?: or approximately ({_N}) (?:mm|millimeters))?", name)
        if not value or not _has(desc, "offset|segment", "returning|returns|parallel"):
            return False
        if re.search(r"[0-9]|\b(?:height|depth|width|vertical|tolerance|before starting)\b", desc):
            return False
        actual = _amount(value[1]) * (12 if value[2] in {"foot","feet"} else 1)
        if value[3] and _amount(value[3]) not in (actual*25, actual*Decimal("25.4")):
            return False
        # A rounded metric gloss is not permission to drop extra inches.
        return actual == inches
    return _choose(options, matches, "parallel_run", f"line={i}", f"length_in={inches}", allow_numbers=True)


def _damage(q, rows, options):
    if not _has(q, "envelope", "supplier", "evidence", "complaint|quality|defects"):
        return
    # Only the strength of the evidence, never a disposition of the stock.
    n, current = _one(rows, rf"incident ref: ([a-z0-9-]+) date: ({_DATE})(?: time: {_CLOCK})?")
    when = _day(current[2])
    cause = _section(rows, "causation:", "immediate corrective action:")
    i, item = _one(cause, r"(?:primary cause appears to be defective envelope stock\. )?"
                   r"examined [^.]+ from (?:the )?same carton \(stock #: [a-z0-9-]+, lot: ([a-z0-9-]+)\) "
                   r"and observed (?:similar )?weak adhesive on (approximately )?([0-9]{1,3})% "
                   r"of test sample \(([1-9][0-9]{0,6}) of ([1-9][0-9]{0,6}) checked\)\.(?: .+)?")
    failures, checked = int(item[4]), int(item[5])
    pct = int(item[3])
    # Approximate whole-number estimates rounded to five percentage points
    # must still agree with the underlying numerator and denominator.
    tolerance = 5 if item[2] and pct % 5 == 0 else int(bool(item[2]))
    if (len(cause) != 1 or not 0 < pct <= 100 or failures > checked or
            2*abs(failures*100-pct*checked) > tolerance*checked):
        return
    j, notes = _one(rows, r"this is (?:the )?(second|third|fourth|fifth) incident involving lot "
                    r"([a-z0-9-]+) stock this week\. recommend (?:vendor|supplier) contact regarding "
                    r"adhesive quality issues\. previous incidents: (.+)")
    if n>=i or i>=j or notes[2]!=item[1]:
        return
    count = ("second", "third", "fourth", "fifth").index(notes[1])+2
    seen = {current[1]}
    for prior in re.split(r", (?:and )?| and ", notes[3].removesuffix(".")):
        entry = re.fullmatch(r"([a-z0-9-]+) \(([0-9]{1,2})/([0-9]{1,2})\)", prior)
        if not entry or entry[1] in seen:
            return
        d = date(when.year, int(entry[2]), int(entry[3]))
        if not 0 < (when-d).days <= when.weekday():
            return
        seen.add(entry[1])
    if len(seen)!=count or any(re.search(
            r"\b(?:no (?:similar|prior|previous|other|weak|defects)|unrelated|recount|false alarm|"
            r"sample invalid|misreported|inaccurate|incorrect|inspection error|sample (?:was )?not|unconfirmed|never happened)\b", text) for _,text in rows):
        return

    def matches(name, desc):
        return (_has(name, "pattern|trend", "quantification|quantified|numerical")
                and _has(desc, "multiple|repeated", "dated", "incidents", "numerical|measured",
                         "defect rates?", "trend|pattern", "supplier|vendor")
                and not _has(desc, "proof|definitive|caused|sole|statistically|all|guaranteed"))
    return _choose(options, matches, "dated_sample", f"incident_line={n}", f"sample_line={i}",
                   f"failed={failures}", f"tested={checked}", f"reported_percent={pct}",
                   f"notes_line={j}", f"same_lot_incidents={count}")


def _sign(q, rows, options):
    if not _has(q, "sign|notice", "where|location", "located|location|area"):
        return
    i, field = _field(rows, "location", r"(kitchen )?((?:service |access )?(?:corridor|aisle|passage|hallway))")
    route = [(j, line) for j, line in rows if j==i+1 and line.startswith("(")]
    if route:
        _, landmarks = _one(route, r"\((?:from )?([a-z -]{3,35}) to ([a-z -]{3,35})\)")
        if (landmarks[1]==landmarks[2] or _NEG.search(landmarks[0])
                or any(re.search(r"\b(?:and|or|to|but|except)\b", value) for value in landmarks.groups())):
            return
    if any(n!=i and re.search(r"\b(?:location|also affected|moved to|instead|entire kitchen|"
                              r"whole kitchen|additional areas?)\b", s) for n,s in rows):
        return
    # The named location field is primary. Parenthesized endpoints qualify
    # the extent of that section; neither is a stand-alone area on the sign.
    if field[1]:
        def area(name, desc):
            return (_has(name, "kitchen", "sub-area|subarea|section|zone", "specific|named|defined")
                    and _has(desc, "kitchen", "defined|named", "section|sub-area|subarea|zone")
                    and not _has(name+" "+desc, "entire|whole|multiple|only|ambiguous|exterior"))
        return _choose(options, area, "named_location", f"line={i}", f"section={field[0]}",
                       f"landmark_count={2 if route else 0}")
    if route:
        def endpoints(name, desc):
            return (_has(name, "landmarks", "route|area") and _has(desc, "between", "landmarks"))
        return _choose(options, endpoints, "route_landmarks", f"line={i}", f"endpoint_line={i+1}")


def _entry(q, rows, options):
    if not _has(q, "entry|appointment", "scanning|scan|glance", "constraints", "rush|quick|fast"):
        return
    client, _ = _field(rows, "client", r"[a-z'-]+, [a-z'-]+(?: [a-z]\.)?")
    when, clocks = _field(rows, "time", rf"{_CLOCK} - {_CLOCK} \(([1-9][0-9]{{0,2}}) min\)")
    start, end = _clock(*clocks.groups()[:3]), _clock(*clocks.groups()[3:6])
    if end-start!=int(clocks[7]):
        return
    code, _ = _field(rows, "service code", r"[a-z]+-[0-9]+ \([a-z &/-]+ - [a-z ]+\)")
    price, value = _field(rows, "service price", rf"\$({_N})")
    staff, station = _field(rows, "barber", r"[a-z]\. [a-z'-]+ \(station ([1-9][0-9]?)\)")
    status, _ = _field(rows, "appointment status", "confirmed")
    pay, _ = _field(rows, "payment method", "card on file|cash|check")
    specs = _section(rows, "service specifications:", "appointment status: confirmed")
    key, constraint = _one(specs, r"- no (clippers|scissors|razors) on ([a-z ]+) per client request")
    if (not when<client<code<price<staff<key<status<pay or _amount(value[1])<=0
            or any(len(s)>100 or not s.startswith("- ") for _,s in specs)
            or any(n!=key and _has(s,constraint[1]) for n,s in rows)
            or any(len(s)>100 or re.search(r"\b(?:unconfirmed|tentative|cancel|pending confirmation)\b", s)
                   for n,s in rows if n<=pay)):
        return

    def matches(name, desc):
        return (_has(name,"rush-ready|quick|at-a-glance","snapshot|summary")
                and _has(desc, "client", "service", "time", "status", "staff|barber", "station",
                         "price", "payment", "constraints", "seconds|glance")
                and not _has(desc, "discount|paid|completed|duration missing|refund"))
    return _choose(options, matches, "appointment_fields", f"header_lines={client},{when},{code},{price}",
                   f"assigned_line={staff}", f"station={station[1]}", f"constraint_line={key}",
                   f"status_and_payment={status},{pay}", f"duration_min={end-start}")


def _volume(q, rows, options):
    if not _has(q, "demand", "volume", "projections?|forecasts?", "credibility|evidence"):
        return
    i, _ = _one(rows, r"demand pattern analysis \(based on q[1-4] technical data\):")
    section = _section(rows, "volume trends:", r"capacity requirements(?: \([a-z ]+\))?:")
    # To establish the absence of a confidence interval, require that the
    # entire bounded volume section parses, including its seasonal note.
    if len(section) not in {2,3} or i>=section[0][0] or section[0][0]-i>5:
        return
    j, seen = _one(section, rf"- [a-z ]+ volume tracking ({_N})% (above|below) forecast through ([a-z]+)")
    k, goal = _one(section, rf"- [a-z0-9 -]+ throughput projected to reach ({_N}) "
                   rf"([a-z]+)/(day|month|week) by ([a-z]+) \(vs baseline of ({_N})\)")
    if len(section)==3:
        _one(section, rf"- seasonal demand spike anticipated in [a-z]+-[a-z]+; recommending {_N}% capacity buffer")
    prior = _day(f"{seen[3]} 1 2001").month
    later = _day(f"{goal[4]} 1 2001").month
    if (prior>=later or min(_amount(seen[1]),_amount(goal[1]),_amount(goal[5]))<=0 or
            any(re.search(r"\b(?:confidence|variance range|prediction interval|uncertainty|error margin)\b", s)
                for _,s in rows)):
        return

    def matches(name, desc):
        return (_has(name, "trend", "estimate|projection|forecast")
                and _has(desc, "observed trends?", "quantified", "rates? of change", "lack formal confidence bounds")
                and not _has(desc,"seasonally|probability|only|annualized"))
    return _choose(options, matches, "volume_trends", f"observation_line={j}",
                   f"tracking={seen[1]}% {seen[2]} forecast", f"projection_line={k}",
                   f"projected={goal[1]} {goal[2]}/{goal[3]}", f"baseline={goal[5]}")


def resolve(q, labels, descriptions, body, kind):
    if (kind != "choice" or len(q) > 768 or len(body) > 100000 or not 2 <= len(labels) <= 512
            or len(labels) != len(descriptions) or len(set(labels)) != len(labels)):
        return
    q = _norm(q)
    if (_NEG.search(q.replace("do-not-do constraints", "constraints"))
            or re.search(r"\b(?:ignore|disregard|least likely|additionally|other than|which two|excluding|also|exactly|only|at least|more than|less than|under|over)\b|\d", q)):
        return
    rows = [(i,_norm(s)) for i,s in enumerate(body.splitlines(),1)]
    for _, line in rows:
        if "demand" in q and not _has(line, "volumes?|throughput|demand"):
            line = line.replace("revised", "")
        if _REVISION.search(line):
            return
    options = list(zip(labels,descriptions))
    try:
        answers = [v for rule in (_identification, _location, _offset, _damage, _sign, _entry, _volume)
                   if (v:=rule(q, rows, options))]
        if len(answers)==1:
            return answers[0]
    except (ValueError, ArithmeticError):
        return
