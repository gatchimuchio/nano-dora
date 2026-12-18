"""Typed document readings for retail, appointments, reviews and stock control.

A rule is selected from the requested relation. It must bind that relation
to the record's own field(s). Lack of a matching document is never False.
"""
import re

from .records import _amount, _clock, _compare, _day, _one, _DATE, _CLOCK, _CMP, _Q, _N


def _hit(line, name, *details, truth=True):
    return truth, name, (f"line={line}", *details)


def _read(rows, pattern):
    return _one(rows, "^(?:" + pattern + ")$")


def _review(q, rows):
    count = re.fullmatch(
        rf"(?:were )?({_CMP}) ({_Q}) (spelling|punctuation|grammar) errors (?:identified|found)"
        r"(?: across the entire document| in the ([a-z -]+))?", q)
    if count:
        op, bound, category, title = count.groups()
        if title:
            _read(rows, rf"document title: {re.escape(title)}(?: - [a-z0-9 -]+)?")
        i, _ = _read(rows, rf"[☑☒] {category} check [—-] completed")
        section = rows[i:i+3]
        if any(re.match(r"[☑☒☐]", text) for _, text in section):
            return
        n, m = _read(section, r"errors (?:identified and corrected|found): ([0-9]{1,7})")
        return _compare("review_category_count", n, int(m[1]), op, _amount(bound), "errors")
    style = re.fullmatch(r"is the (?:editorial )?style guide used for (grammar|punctuation|spelling) "
                         r"(?:evaluation|review) identified by name or version", q)
    if style:
        i, _ = _read(rows, rf"[☑☒] {style[1]} check [—-] completed")
        start = next((j for j, line in rows[i:] if line.startswith(("☑", "☒", "☐"))), len(rows)+1)
        n, m = _read(rows[i:start-1], r"style guide reference: [a-z -]{3,90}, ([0-9]{1,3})(?:th|st|nd|rd) ed\.")
        return _hit(n, "style_edition", f"check={style[1]}", f"edition={m[1]}")
    if re.fullmatch(r"typography verification covered both font (?:type|family) and font size(?: requirements)?", q):
        n, m = _read(rows, r"font: ([a-z ]{2,40}) ([0-9]{1,3})pt(?: [a-z0-9 ,]+)? [—-] verified")
        return _hit(n, "typography", f"family={m[1]}", f"size_pt={m[2]}")
    severity = re.fullmatch(
        r"(?:were any|the review identified at least one) (critical|minor|moderate)(?:-severity)? "
        r"(?:errors?|defects?)(?: identified(?: during the review)?| requiring immediate correction"
        r" before any further approval steps)?", q)
    top = re.fullmatch(r"were any defects classified at the highest severity level", q)
    sum_check = re.fullmatch(r"(?:the )?document reports a single total (?:defect|error) count that "
                             r"equals the sum of the counts across all severity categories", q)
    if severity or top or sum_check:
        i, total = _read(rows, r"total (?:errors|defects) found: ([0-9]{1,7})")
        counts = {}
        for n, line in rows:
            item = re.fullmatch(r"([a-z]+) (?:errors|defects)(?: \([a-z /-]+\))?: ([0-9]{1,7})", line)
            if item and item[1] != "total":
                if item[1] in counts:
                    return
                counts[item[1]] = int(item[2])
        if set(counts) != {"critical", "minor", "moderate"}:
            return
        if sum_check:
            return _compare("severity_total", i, sum(counts.values()), "exactly", int(total[1]), "defects")
        if sum(counts.values()) != int(total[1]):
            return
        category = "critical" if top else severity[1]
        if "requiring" in q and counts[category]:
            return
        return _compare("severity_" + category, i, counts[category], "above", 0, "defects")
    elapsed = re.fullmatch(
        rf"(?:did the review process extend across|does the elapsed time between receipt and completion "
        rf"timestamps indicate the review required) ({_CMP}) ({_Q}) (business|calendar) days"
        r"(?: from receipt to completion)?", q)
    if elapsed:
        pattern = rf"({_DATE}) at {_CLOCK}"
        i, start = _read(rows, "received for review: " + pattern)
        j, end = _read(rows, "review completed: " + pattern)
        days = (_day(end[1]) - _day(start[1])).days
        delta = days*1440 + _clock(*end.groups()[1:]) - _clock(*start.groups()[1:])
        if delta < 0 or (days and elapsed[3] == "business"):
            return
        # A same-day interval shorter than one day cannot exceed an
        # integral positive number of days, even allowing for holidays.
        op, value = elapsed[1], _amount(elapsed[2])
        if op not in ("more than", "over", "exceed") or value < 1 or days == value:
            return
        return _compare("review_elapsed", f"{i},{j}", days, op, value, "calendar days")


def _booking(q, rows):
    span = re.fullmatch(
        rf"does the appointment window(?: allocated)? span ({_Q}) minutes or (less|more)"
        r"(?:, allowing the station to be reassigned within the hour)?", q)
    if span:
        n, m = _read(rows, rf"(?:appointment )?time: {_CLOCK} [-–] {_CLOCK} \(([0-9]{{1,4}}) min\)")
        minutes = _clock(*m.groups()[3:6]) - _clock(*m.groups()[:3])
        if minutes == int(m[7]) and minutes > 0:
            return _compare("appointment_window", n, minutes, "at most" if span[2] == "less" else "at least",
                            _amount(span[1]), "minutes")
    pricing = re.fullmatch(
        rf"(?:the )?service pric(?:e|ing)(?: documented for this appointment)? ({_CMP}) "
        rf"({_Q}) dollars(?: before (?:any )?gratuity(?: calculation)?)?", q)
    if pricing:
        n, m = _read(rows, rf"service price: \$({_N})")
        if "gratuity" in q and any(re.search(r"\b(?:tip|gratuity) included\b", s) for _, s in rows):
            return
        return _compare("service_price", n, _amount(m[1]), pricing[1], _amount(pricing[2]), "USD")
    gratuity = re.fullmatch(
        rf"(?:does the gratuity behavior indicate )?(?:this |the )?client typically tips ({_CMP}) ({_N})%", q)
    if gratuity:
        n, m = _one(rows, rf"(?:^|\. )(?:usually|typically) tips ({_N})%(?:\.|$)")
        return _compare("tip_rate", n, _amount(m[1]), gratuity[1], _amount(gratuity[2]), "percent")
    if re.fullmatch(r"(?:the )?appointment (?:confirmation )?status (?:shows|indicates) (?:that )?"
                    r"the client has (?:acknowledged the scheduled time|confirmed(?: rather than remaining tentative)?)", q):
        n, status = _read(rows, r"appointment status: (confirmed|tentative|unconfirmed)")
        return _hit(n, "booking_state", f"status={status[1]}", truth=status[1] == "confirmed")
    if re.fullmatch(r"(?:the )?service code(?: used)? follows an alphanumeric format rather than "
                    r"a purely numeric one", q):
        n, field = _read(rows, r"service code: ([a-z0-9-]+)(?: \([^)]+\))?")
        value = field[1].replace("-", "")
        if any(c.isdigit() for c in value):
            return _hit(n, "service_code_type", "contains_digits", truth=not value.isdigit())
    if re.fullmatch(r"(?:the )?workstation location is identified by number rather than by "
                    r"(?:barber|employee|technician) name only", q):
        n, m = _read(rows, r"(?:barber|employee|technician): [a-z .'-]+ \(station ([0-9]{1,4})\)")
        return _hit(n, "station_number", f"station={m[1]}")
    if re.fullmatch(r"(?:the )?(?:entry|record) contains at least two distinct contact methods for "
                    r"reaching the client(?: \(for example, phone and email\))?", q):
        i, _ = _read(rows, r"client: [a-z ,.'-]+")
        j, _ = _read(rows, r"phone: \([0-9]{3}\) [0-9]{3}-[0-9]{4}")
        n, _ = _read(rows, r"e-?mail: [a-z0-9._+-]+@[a-z0-9.-]+\.[a-z]{2,20}")
        if {j, n} == {i+1, i+2}:
            return _hit(i, "client_contacts", "phone+email")


def _lost(q, rows):
    hold = re.fullmatch(rf"does the holding period extend beyond ({_Q}) days from the discovery date", q)
    discard = re.fullmatch(rf"(?:the )?retention period(?: specified)? allows ({_CMP}) ({_Q}) days "
                           r"before disposal(?: procedures may begin)?", q)
    if hold or discard:
        i, first = _read(rows, rf"date found: ({_DATE})")
        n, end = _read(rows, rf"hold until: ({_DATE})(?: \(([0-9]{{1,4}})-day retention\))?")
        days = (_day(end[1]) - _day(first[1])).days
        if days < 0 or (end[2] and days != int(end[2])):
            return
        if discard:
            _, removal = _read(rows, rf"disposal date: ({_DATE})")
            if (_day(removal[1]) - _day(end[1])).days not in (0, 1):
                return
        return _compare("retention", f"{i},{n}", days, "more than" if hold else discard[1],
                        _amount(hold[1] if hold else discard[2]), "days")
    if re.fullmatch(r"(?:was the |the )?item (?:was )?found in a locker (?:area|room) rather than "
                    r"a (?:coatroom or other common area|common space(?: like a hallway or lobby)?)", q):
        n, place = _read(rows, r"location found: (?:(?:men|women)'s )?(locker room|coatroom|lobby|hallway)(?:, .*)?")
        return _hit(n, "discovery_site", f"room={place[1]}", truth=place[1] == "locker room")
    if re.fullmatch(r"(?:did the attendant record a second verification witness when documenting cash or valuables|"
                    r"has supervisory review or verification been completed and documented on this item)", q):
        i, _ = _read(rows, r"found by: [a-z. '-]+(?: \([a-z]+\))?")
        n, _ = _one(rows, r"(?:^|\. )cash counted and verified by supervisor [a-z]\. [a-z'-]+(?: at intake)?\.")
        finder = rows[i-1][1].partition(": ")[2].partition(" (")[0]
        if finder not in rows[n-1][1]:
            return _hit(n, "second_verifier", f"finder_line={i}", "supervisor_verified")


def _stock(q, rows):
    schedule = re.fullmatch(r"does the document specify a date for the next scheduled inventory count", q)
    close = re.fullmatch(r"(?:the )?next inventory count is scheduled to occur during the closing shift", q)
    if schedule or close:
        n, m = _read(rows, r"next count due: ([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})"
                     r"(?: - [0-9]{1,2}(?::[0-5][0-9])?(?:am|pm) (close|opening))?")
        date = m[1].split("/")
        if len(date[-1]) == 2:
            date[-1] = "20" + date[-1]
        _day("/".join(date))
        if schedule or m[2]:
            return _hit(n, "inventory_schedule", f"mark={m[2]}", truth=bool(schedule) or m[2] == "close")
    par = re.fullmatch(r"([a-z -]{2,32}) stock is recorded as being (at or above|below) "
                       r"(?:its |the )?par value", q)
    shortage = re.fullmatch(r"(?:the )?(?:documentation indicates that )?([a-z -]{2,30}) supply "
                            r"(?:at the workstation )?(?:currently )?falls short of the established minimum", q)
    units = re.fullmatch(r"(?:the )?document lists on-hand quantities for ingredients in at least two different "
                         r"unit types(?: \(e\.g\., [a-z, ]+\), not a single consistent unit throughout)?", q)
    named = re.fullmatch(r"(?:the )?document includes at least one [“\"]minimum required[”\"] level "
                         r"\(par\) value for an ingredient in addition to the on-hand count", q)
    if not (par or shortage or units or named):
        return
    i, _ = _read(rows, r"item on hand par(?: notes)?")
    items = []
    for n, line in rows[i:]:
        if not line and items:
            break
        item = re.fullmatch(r"([a-z -]+)(?: \([a-z -]+\))? ([0-9]{1,6}) "
                            r"(balls?|bags?|gal|btl|cont\.|bunch|cans?|lbs?) ([0-9]{1,6})(?: .*)?", line)
        if item:
            items.append((n, item[1], int(item[2]), item[3], int(item[4])))
    if units or named:
        types = sorted({unit.rstrip("s") for _, _, _, unit, _ in items})
        if len(types) >= (2 if units else 1):
            return _hit(i, "inventory_columns", f"types={','.join(types)}", f"matched_rows={len(items)}")
        return
    subject = (par or shortage)[1]
    group = [x for x in items if x[1] == subject or (shortage and x[1].endswith(" "+subject))]
    if not group or (par and len(group) != 1) or len({v[1] for v in group}) != len(group):
        return
    outcomes = {count < limit for _, _, count, _, limit in group}
    if len(outcomes) == 1:
        return _hit(i, "par_comparison", *(f"line={n},stock={v},par={p}" for n, _, v, _, p in group),
                    truth=outcomes.pop() == (bool(shortage) or par[2] == "below"))


def _tag(q, rows):
    if re.fullmatch(r"(?:the )?item count for the (?:batch|lot) is (?:explicitly )?quantified "
                    r"as a total number of pieces", q):
        n, m = _read(rows, r"(?:article|item) count: ([0-9]{1,7}) (?:pieces|pcs)")
        return _hit(n, "article_count", f"pieces={m[1]}")
    if re.fullmatch(r"does the (?:batch|lot) identification include a date stamp that would establish "
                    r"when sorting occurred", q):
        i, _ = _read(rows, r"(?:batch|lot) (?:id|#): [a-z0-9-]+")
        n, m = _read(rows, rf"date sorted: ({_DATE})")
        if n == i+1:
            return _hit(n, "sorted_stamp", f"date={_day(m[1])}")
    if re.fullmatch(r"is the sorter(?: or processor)? identity traceable from the information recorded "
                    r"on this (?:tag|ticket)", q):
        n, _ = _read(rows, r"sorted by: [a-z]+\.? [a-z'-]{2,40}")
        return _hit(n, "sorter", "name_recorded")
    if re.fullmatch(r"(?:the )?(?:ticket|tag) records a single (?:batch/lot|lot|batch) identifier"
                    r"(?: that uniquely tracks this set of items through the facility)?", q):
        n, m = _read(rows, r"(?:batch|lot) (?:id|#): ([a-z0-9-]{3,40})")
        if re.search("[0-9]", m[1]):
            return _hit(n, "lot_identifier", "single_code")
    if re.fullmatch(r"is there a recorded calculation showing the equipment capacity utilization "
                    r"percentage for this (?:batch|lot)", q):
        i, lim = _read(rows, rf"max load for [a-z0-9 #/-]+: ({_N}) (lbs|kg)")
        n, m = _read(rows, rf"this (?:lot|batch): ({_N}) {lim[2]} = ({_N})% capacity(?: ✓)?")
        # Report the existence of a calculation without certifying the printed percentage.
        if _amount(lim[1]) > 0 and _amount(m[1]) > 0:
            return _hit(n, "printed_utilization", f"load={m[1]}", f"max={lim[1]}", f"reported_pct={m[2]}")
    selected = re.fullmatch(
        r"(?:the )?(?:designated )?cleaning (?:method|methodology) was selected from at least "
        rf"({_Q}) alternative processing options", q)
    method = re.fullmatch(
        r"(?:the )?cleaning method is specified using a concrete technique designation rather than "
        r"only a general instruction(?: like [“\"]clean\.[”\"])?", q)
    if selected or method:
        n, first = _read(rows, r"cleaning method: ([☒☑☐] [a-z -]+)")
        fields = [first[1]]
        for _, line in rows[n:]:
            if not line:
                break
            if not re.fullmatch(r"[☒☑☐] [a-z -]+", line):
                return
            fields.append(line)
        checked = [x[2:] for x in fields if x[0] != "☐"]
        if len(checked) != 1 or len({x[2:] for x in fields}) != len(fields):
            return
        if selected:
            return _compare("method_options", n, len(fields), "at least", _amount(selected[1]), "options")
        if re.search(r"\b(?:dry-clean|wet wash|leather cleaning|hand wash)\b", checked[0]):
            return _hit(n, "assigned_method", f"method={checked[0]}")
    first = re.fullmatch(r"does the (?:sequential )?workflow specify the first station the "
                         r"(?:batch|lot) should be routed to", q)
    next_action = re.fullmatch(r"is there enough routing detail to tell what comes immediately "
                               r"after sorting(?: \(the next station or action\))?", q)
    route = re.fullmatch(r"(?:the )?workflow instructions are written as a sequenced route "
                         r"through multiple stations rather than a single-step method", q)
    if first or route or next_action:
        i, _ = _read(rows, r"routing instructions:")
        j, name = _read(rows, r"route to ([a-z -]+ station) first")
        if i+1 >= len(rows):
            return
        destination = rows[i][1].partition(" (")[0]
        if name[1] == destination and re.search(r"\bunit #[0-9]+$", rows[i+1][1]):
            return _hit(i, "routing_sequence", f"first_mark={j}", "second=numbered unit")
    concern = re.fullmatch(r"does the (?:document|ticket) explicitly state whether color bleed "
                           r"is a concern for this (?:batch|lot)", q)
    fittings = re.fullmatch(r"(?:does it flag special handling considerations before main processing|"
                            r"the (?:tag|ticket) identifies at least one potential damage factor)"
                            r"(?:[^?]+)?", q)
    if concern or fittings:
        i, _ = _read(rows, "special handling:")
        if concern:
            n, _ = _read(rows, r"(?:⚠ )?all items check for color bleed potential")
        else:
            if "hardware" not in q:
                return
            n, _ = _read(rows, r"(?:⚠ )?[1-9][0-9]* [a-z ]+ w/ metal [a-z]+ - protect hardware")
        if i < n < i+6:
            return _hit(n, "handling_flag", "bleed_check" if concern else "hardware_protection")
    stains = re.fullmatch(r"(?:the )?staining patterns documented on the tag identify the location "
                          r"of stains on the items|does the (?:ticket|tag) document at least one "
                          r"specific staining pattern observed(?: \([^()]+\))?", q)
    if stains:
        n, m = _read(rows, r"([a-z-]+) staining on ([1-9][0-9]*) pcs \(([a-z/ ]+)\)")
        return _hit(n, "stain_distribution", f"quantity={m[2]}", f"location={m[3]}")


def _sign(q, rows):
    method = re.fullmatch(r"(?:was (scrubbing|mopping|sweeping) the method of cleaning performed, as opposed to "
                          r"[a-z ]+|the cleaning work involved (scrubbing|mopping|sweeping) rather than [a-z ]+|"
                          r"does the sign specify that (scrubbing|mopping|sweeping), rather than [a-z ]+, "
                          r"was the floor treatment performed)", q)
    recorded = re.fullmatch(r"does the document indicate the floor-treatment method used"
                            r"(?: \(e\.g\., [a-z ,]+\))?, not just that it is wet", q)
    chemicals = re.fullmatch(r"(?:the )?cleaning activity involves the use of chemical degreasing "
                             r"agents rather than plain water", q)
    if method or recorded or chemicals:
        n, result = _read(rows, r"floor (scrubbed|mopped|swept) with (degreaser solution|plain water|water)")
        operations = {"scrubbed": "scrubbing", "mopped": "mopping", "swept": "sweeping"}
        expected = operations[result[1]]
        if method and expected not in q:
            return
        truth = (expected in method.groups() if method else result[2] == "degreaser solution" if chemicals else True)
        return _hit(n, "floor_treatment", f"method={expected}", f"agent={result[2]}", truth=truth)
    if re.fullmatch(r"(?:the )?sign uses visual symbols or icons in addition to written text", q):
        n, _ = _read(rows, r"\[icon: [a-z][a-z -]{5,90}\]")
        if any(s in ("slip and fall hazard", "cleaning in progress", "caution") for _, s in rows):
            return _hit(n, "icon_with_warning", "warning_present")
    if re.fullmatch(r"(?:the )?sign records who performed the floor work(?: \([^)]+\))?"
                    r"(?:, so responsibility is traceable)?", q):
        n, _ = _read(rows, r"performed by: [a-z]+\.? [a-z'-]+(?:, [a-z -]+)?")
        _one(rows, r"^floor (?:scrubbed|mopped|swept) ")
        return _hit(n, "signed_cleaning", "performer_named")
    if re.fullmatch(r"contact information for questions about the floor cleaning appears "
                    r"(?:somewhere )?on the sign", q):
        n, _ = _read(rows, r"for questions contact: [a-z .-]+ ext\.? [0-9]{2,8}")
        _one(rows, r"^floor (?:scrubbed|mopped|swept) ")
        return _hit(n, "contact_extension", "internal_phone")
    state = re.fullmatch(r"(?:the )?checklist indicates the floor is currently in the "
                         r"[“\"](?:actively )?(wet|dry|damp)[”\"] stage rather than [“\"][a-z/ ]+\.?[”\"]", q)
    count = re.fullmatch(r"does the drying-progress system allow marking multiple stages "
                         rf"\(({_CMP}) ({_Q})\) rather than a simple [“\"]wet/dry[”\"] toggle", q)
    if state or count:
        n, m = _read(rows, r"floor status: ([☒☑☐] (?:wet|dry|damp) - [a-z ]+)")
        labels = [m[1]]
        for _, line in rows[n:]:
            if not line:
                break
            if not re.fullmatch(r"[☒☑☐] (?:wet|dry|damp) - [a-z ]+", line):
                return
            labels.append(line)
        if len({line.split()[1] for line in labels}) != len(labels):
            return
        if count:
            return _compare("drying_states", n, len(labels), count[1], _amount(count[2]), "checkboxes")
        chosen = [s.split()[1] for s in labels if s[0] != "☐"]
        if len(chosen) == 1:
            return _hit(n, "floor_status", f"checked={chosen[0]}", truth=chosen[0] == state[1])


def _clock_fields(q, rows):
    submission = re.fullmatch(
        r"does the (?:sheet|record) specify the deadline by which time records must be forwarded "
        r"to payroll(?: administration)?", q)
    compared = re.fullmatch(
        r"(?:the )?document indicates whether it was submitted on time relative to the stated payroll "
        r"processing deadline", q)
    if submission or compared:
        n, end = _read(rows, rf"forward to: payroll(?: processing)?(?: - [a-z ]+)? by ({_DATE})(?: eod)?")
        deadline = _day(end[1])
        if submission:
            return _hit(n, "payroll_deadline", f"deadline={deadline}")
        i, actual = _one(rows, rf"\bdate submitted: ({_DATE})$")
        return _hit(n, "submission_comparison", f"date_line={i}", f"delta={(_day(actual[1])-deadline).days}")
    sign = re.fullmatch(
        r"(?:the )?supervisor certification contains both a signature and a dated acknowledgment "
        r"of the accuracy of all recorded time data", q)
    if sign:
        i, _ = _one(rows, r"^i certify that the hours recorded above are accurate\b")
        n, m = _read(rows, rf"supervisor signature: [a-z.' -]+ date: ({_DATE})")
        if 0 < n-i < 5:
            return _hit(n, "hours_certified", f"declaration={i}", f"date={_day(m[1])}")
    overtime = re.fullmatch(
        r"at least one employee has recorded overtime hours during the (two-week )?pay period", q)
    threshold = re.fullmatch(rf"did any employee exceed ({_Q}) hours of regular time during this pay period", q)
    if overtime or threshold:
        if overtime and overtime[1]:
            _, dates = _one(rows, rf"^pay period: ({_DATE}) - ({_DATE})(?: |$)")
            if (_day(dates[2]) - _day(dates[1])).days != 13:
                return
        for n, line in rows:
            v = re.fullmatch(rf"pay period total: ({_N}) hrs \(regular: ({_N})(?: / ot: ({_N}))?(?: / pto: ({_N}))?\)", line)
            if not v:
                continue
            hours, regular, extra, leave = [_amount(s or "0") for s in v.groups()]
            if hours != regular + extra + leave:
                continue
            if overtime and extra > 0:
                return _hit(n, "overtime_witness", f"ot={extra}")
            if threshold and regular > _amount(threshold[1]):
                return _hit(n, "regular_witness", f"regular={regular}")
    if re.fullmatch(r"(?:the )?log records a single continuous shift with a documented start time "
                    r"and a documented end time", q):
        i, shift = _read(rows, rf"start time: {_CLOCK} end time: {_CLOCK}")
        duration = _clock(*shift.groups()[3:]) - _clock(*shift.groups()[:3])
        if duration > 0 and not any(re.search(r"\b(?:break|pause|split shift)\b", s) for _, s in rows):
            return _hit(i, "shift_span", f"minutes={duration}")


def _equipment(q, rows):
    # Report what the status field actually says. Do not infer eligibility,
    # electrical safety or authorisation from a numeric measurement.
    compared = re.fullmatch(
        r"(?:did the latest |the current )?test (?:results|measurements) (?:show|showed) degradation "
        r"(?:when )?compared to (?:the )?previous (?:testing cycle's measurements|testing data|cycle values)"
        r"(?: for (?:this circuit|at least one electrical parameter))?", q)
    if compared:
        i, m = _one(rows, r"(?:^|\. )(no degradation|degradation) noted from previous test cycle\.")
        return _hit(i, "test_change", f"observation={m[1]}", truth=m[1] == "degradation")
    unrestricted = re.fullmatch(
        r"(?:the )?circuit was determined to be authorized for continued service without "
        r"restrictions(?: or conditions)?", q)
    restricted = re.fullmatch(
        r"were operating restrictions(?: or loading limitations)? imposed on this circuit following the testing", q)
    if unrestricted or restricted:
        n, status = _one(rows, r"(?:^|\. )(?:cable|circuit) approved for continued operation (with|without) restrictions\.")
        _read(rows, r"circuit designation: .+")
        return _hit(n, "operating_restrictions", f"statement={status[1]} restrictions",
                    truth=(status[1] == "with") == bool(restricted))
    unit = re.fullmatch(r"were the insulation resistance values recorded in (megohms|ohms)", q)
    readings = re.fullmatch(
        r"does the record include the specific megohm values obtained during insulation resistance "
        r"testing rather than only indicating pass/fail outcomes", q)
    phase = re.fullmatch(r"phase ([abc]) showed (lower|higher) insulation resistance than phase ([abc]) "
                         r"during testing", q)
    if unit or readings or phase:
        i, row = _one(rows, r"^insulation resistance(?: @ [0-9]+kv dc)?: (.+?)(?: - (?:pass|fail))?$")
        pattern = rf"({_N}) (ω|megohms|milliohms|ohms) \(phase ([abc])\)"
        entries = re.findall(pattern, row[1])
        if not entries or re.sub(pattern, "", row[1]).strip(" ,"):
            return
        values = {label: _amount(number) for number, _, label in entries}
        if len(values) != len(entries) or len({u for _, u, _ in entries}) != 1:
            return
        if phase and phase[1] != phase[3] and {phase[1], phase[3]} <= set(values):
            op = "below" if phase[2] == "lower" else "above"
            return _compare("phase_reading", i, values[phase[1]], op, values[phase[3]], entries[0][1])
        observed = entries[0][1]
        observed = "ohms" if observed == "ω" else observed
        if unit:
            return _hit(i, "resistance_unit", f"unit={observed}", truth=observed == unit[1])
        if readings and observed == "megohms":
            return _hit(i, "resistance_readings", f"count={len(entries)}")
    if re.fullmatch(r"does the record include the technician's license or certification number", q):
        i, _ = _one(rows, r"^technician: [a-z. '-]+, (?:id# [a-z0-9-]+, )?[a-z ]+ "
                    r"(?:license|certification) #[a-z-]*[0-9]{3,12}$")
        return _hit(i, "technician_credential", "identifier_present")
    if re.fullmatch(r"(?:the )?work order number recorded in this entry can be traced to a completion timestamp", q):
        i, _ = _read(rows, r"work order: [a-z0-9-]*[0-9]")
        j, m = _read(rows, r"completion time: ((?:[01][0-9]|2[0-3]):[0-5][0-9])(?: hrs)?")
        if j == i+1:
            return _hit(i, "work_order_clock", f"time={m[1]}")
    if re.fullmatch(r"(?:the )?(?:log|document) records? (?:that )?no breakage incidents occurred"
                    r"(?: during this shift)?|no breakage incidents occurred during this shift", q):
        i, _ = _one(rows, r"(?:^|\. )no breakage\.")
        if sum(line.count("breakage") for _, line in rows) == 1:
            return _hit(i, "breakage_statement", "explicit_zero")


def resolve(q, rows):
    if len(q) > 600 or re.search(r"\b(?:except|unless|ignore|disregard|excluding|instead of)\b", q):
        return
    return (_review(q, rows) or _booking(q, rows) or _lost(q, rows) or _stock(q, rows)
            or _tag(q, rows) or _sign(q, rows) or _clock_fields(q, rows) or _equipment(q, rows))
