"""Typed field and table readers for administrative and operations records.

A question selects a relation; observations come solely from the current
record. Ordinal and duration fields are compared using their stated units.
"""
from datetime import date
from decimal import Decimal
import re

from .records import _N, _Q, _CMP, _DATE, _amount, _compare, _day, _one
from .forms import _read, _fact


def _has(text, *patterns):
    return all(re.search(r"\b(?:" + pat + r")\b", text) for pat in patterns)


def _section(rows, header):
    """Read a single, blank-line delimited list."""
    start, _ = _read(rows, header)
    part = []
    for i, line in rows[start:]:
        if line.endswith(":"):
            break
        if line:
            part.append((i, line))
        elif part:
            break
    if not part:
        raise ValueError
    return part


def _attendance(q, rows):
    if not _has(q, "instructor|class|attendance|roster|absences?|tardiness|coding system|arriving late"):
        return
    _read(rows, "(?:class )?attendance roster")
    i, _ = _read(rows, "legend:")
    header = rows[:i-1]
    if _has(q, "instructor's name", "administrative", "header|metadata") and not _has(
            q, "rank|title|signature|email|number"):
        n, _ = _read(header, r"instructor: (?:dr\. |prof\. )?[a-z'-]{2,32} [a-z'-]{2,32}")
        return _fact(n, "instructor_header", f"before_legend={i}")
    if _has(q, "meeting location", "class sessions"):
        n, m = _read(header, r"location: [a-z0-9 -]+, room ([a-z0-9-]+)")
        return _fact(n, "classroom", f"room={m[1]}")
    if _has(q, "class meeting time", "recorded", "metadata"):
        n, m = _read(header, r"meeting days/time: [a-z/]+ ((?:1[012]|[1-9]):[0-5][0-9])"
                           r"-((?:1[012]|[1-9]):[0-5][0-9]) (am|pm)")
        return _fact(n, "meeting_clock", f"period={m[1]}-{m[2]} {m[3]}")
    if _has(q, "attendance period", "specific start date", "end date"):
        n, m = _read(header, r"attendance period: ([a-z]+ [0-9]{1,2}) - ([a-z]+ [0-9]{1,2}), ([0-9]{4})")
        first, last = (_day(f"{part} {m[3]}") for part in m.groups()[:2])
        if last >= first:
            return _fact(n, "attendance_endpoints", f"first={first}", f"last={last}")
    legend = {}
    for n, line in rows[i:]:
        if not line:
            break
        # The outer record parser strips a leading '*' list marker.
        if line.startswith("= "):
            line = "* " + line
        item = re.fullmatch(r"(\S{1,5}) = ([a-z+ -]+?)(?: \([a-z0-9 :]+\))?", line)
        if not item or item[1] in legend:
            return
        desc = line.partition(" = ")[2]
        if re.fullmatch(r"absent \(unexcused\)|unexcused absence", desc):
            meaning = "unexcused"
        elif item[2] == "excused absence":
            meaning = "excused"
        else:
            meaning = item[2]
        legend[item[1]] = meaning
    if _has(q, "excused", "unexcused", "categor(?:y|ies)", "absences"):
        if {"excused", "unexcused"} <= set(legend.values()):
            return _fact(i, "absence_codes", "excused+unexcused")
    if _has(q, "punctuality|tardiness|arriving late", "separately|separate"):
        needed = {"tardy"}
        if "early departure" in q:
            needed.add("early departure")
        elif _has(q, "full absences|missing class"):
            needed.update(("excused", "unexcused"))
        if len(needed) > 1 and needed <= set(legend.values()):
            return _fact(i, "attendance_codes", f"separate={','.join(sorted(needed))}")
    if _has(q, "explicit indicator", "left early") and "early departure" in legend.values():
        return _fact(i, "early_departure_code", "dedicated_status")
    count = re.fullmatch(rf"did any student accumulate ({_Q}) or more unexcused absences"
                         r"(?: during the recorded period)?", q)
    first_absent = _has(q, "first recorded session", "unexcused absence followed by presence", "next recorded session")
    definitions = _has(q, "legend|key", "each attendance code")
    complete = _has(q, "every scheduled class meeting", "attendance mark recorded")
    if not (count or first_absent or definitions or complete):
        return
    head, table = _read(rows, r"student name((?: \| [0-9]{1,2}/[0-9]{1,2})+)")
    k, total = _read(rows, r"enrollment count: ([0-9]{1,4})")
    dates = [d.strip() for d in table[1].split("|")[1:]]
    if k <= head or len(set(dates)) != len(dates) or len(dates) < 2:
        return
    people = {}
    for n, row in rows[head:k-1]:
        if "|" not in row or row.startswith("|"):
            continue
        name, *codes = (s.strip() for s in row.split("|"))
        if (not re.fullmatch(r"[a-z'-]+, [a-z. '-]+", name) or name in people
                or len(codes) != len(dates) or not set(codes) <= legend.keys()):
            return
        people[name] = [legend[c] for c in codes]
    if not people or len(people) != int(total[1]):
        return
    if definitions:
        return _fact(i, "complete_legend", f"codes={len(legend)}", f"rows={len(people)}")
    if not {"unexcused", "excused", "present"} <= set(legend.values()):
        return
    if count:
        maximum = max(marks.count("unexcused") for marks in people.values())
        return _compare("absence_maximum", head, maximum, "at least", _amount(count[1]), "sessions")
    if first_absent:
        matches = sum(v[:2] == ["unexcused", "present"] for v in people.values())
        return _fact(head, "first_two_sessions", f"matching={matches}", truth=matches > 0)
    if complete:
        _, period = _read(header, r"attendance period: ([a-z]+ [0-9]{1,2}) - ([a-z]+ [0-9]{1,2}), ([0-9]{4})")
        _, days = _one(header, r"^meeting days/time: ([a-z/]+) ")
        weekdays = "mon tue wed thu fri sat sun".split()
        indices = {weekdays.index(name) for name in days[1].split("/")}
        first, last = (_day(f"{part} {period[3]}") for part in period.groups()[:2])
        scheduled = [date.fromordinal(d) for d in range(first.toordinal(), last.toordinal()+1)
                     if date.fromordinal(d).weekday() in indices]
        if [f"{d.month}/{d.day}" for d in scheduled] == dates:
            return _fact(head, "attendance_grid", f"sessions={len(dates)}", f"students={len(people)}")


def _setup_time(q, rows):
    if not _has(q, "camera|shoot|filming|takes|frame rate|fps|setup time"):
        return
    subject = re.search(r"\b(track|crane|drone)(?:-mounted)? camera\b", q)
    limit = re.search(rf"\b({_CMP}) ({_Q}) (hours?|minutes?)\b", q)
    if subject and limit and _has(q, "setup time|setups? required"):
        n, m = _read(rows, r"setup time: (.+)")
        times = {}
        for sequence in m[1].split(", "):
            part = re.fullmatch(r"([a-z]+) (?:([0-9]{1,3})hrs? )?([0-9]{1,4})min", sequence)
            if not part or part[1] in times:
                return
            times[part[1]] = int(part[2] or 0)*60 + int(part[3])
        if subject[1] in times:
            return _compare("setup_minutes", n, times[subject[1]], limit[1],
                            _amount(limit[2])*(60 if "hour" in limit[3] else 1), "minutes")
    starts = [(n, t) for n, t in rows if re.fullmatch(r"setup #[0-9]{1,12} - [a-z0-9 /-]+", t)]
    if not starts:
        return
    # Presence, comparison and agreement are different predicates. The
    # supported presence grammar cannot absorb adjectives or a threshold.
    presence = re.fullmatch(
        r"(?:(?:the )?(?:document|log|record) (?:records|lists|specifies)|"
        r"does the (?:document|log|record) (?:record|list|specify)) "
        r"(?:the )?(?:specific )?frame rates?(?: used)? for each camera"
        r"(?: configuration| setup)?(?: during the shoot)?", q)
    ground = re.fullmatch(
        rf"(?:the )?frame rate (?:for|of) the (?:primary )?ground-based camera "
        rf"({_CMP}) ({_N}) fps", q)
    if presence or ground:
        if len({t.split()[1] for _, t in starts}) != len(starts):
            return
        frames = []
        for (n, name), (end, _) in zip(starts, starts[1:]+[(len(rows)+1, "")]):
            region = rows[n:end-1]
            _read(region, r"camera: .+")
            j, settings = _read(region, r"settings: (.+)")
            rate = re.fullmatch(rf"[^,]+ ({_N})fps,.*", settings[1])
            if not rate or settings[1].count("fps") != 1 or _amount(rate[1]) <= 0:
                return
            if ground and not _has(name, "dolly|track|crane|tripod"):
                continue
            frames.append((j, _amount(rate[1])))
        if presence:
            return _fact(starts[0][0], "per_setup_fps", *(f"line={j},fps={v}" for j, v in frames))
        if ground and frames and len({v for _, v in frames}) == 1:
            return _compare("common_frame_rate", frames[0][0], frames[0][1], ground[1], _amount(ground[2]), "fps")
    if _has(q, "fps|frame rates?"):
        return
    wind = _has(q, "wind conditions", "documented", "aerial filming")
    instability = _has(q, "takes", "unusable", "vibration|instability", "mount|support")
    technical = _has(q, "multiple takes", "technical equipment issues", "single shot")
    if wind or instability or technical:
        for (n, name), (end, _) in zip(starts, starts[1:]+[(len(rows)+1, "")]):
            region = rows[n:end-1]
            if wind and not _has(name, "aerial|drone"):
                continue
            takes = [(j, s) for j, s in region if re.match(r"take [0-9]{1,12} - ", s)]
            for j, line in takes:
                if not re.fullmatch(r"take [0-9]{1,12} - ng \([^()]+\)", line):
                    continue
                if wind and _has(line, "wind shear|crosswind|gusts"):
                    return _fact(j, "wind_interruption", f"setup={n}", "take_rejected")
                motion = _has(line, "gimbal drift|camera shake|tripod vibration")
                if instability and motion:
                    return _fact(j, "unstable_mount", f"setup={n}", "take_rejected")
                if technical and (motion or "radio interference" in line):
                    if any(k > j and re.match(r"take [0-9]{1,12} - (?:good|circle)\b", text) for k, text in takes):
                        return _fact(j, "technical_retake", f"setup={n}", "rejected_then_accepted")


def _inches(feet, inches):
    if int(inches) >= 12:
        raise ValueError
    return 12*int(feet) + int(inches)


def _layout(q, rows):
    if not _has(q, "wall|openings?|tie-in|layout|datum"):
        return
    if _has(q, "wall", "angle|angled", "divisible"):
        divisor = re.search(rf"divisible by ({_N})(?: degrees)?$", q)
        if divisor and _amount(divisor[1]) > 0:
            n, angle = _read(rows, rf"angle: ({_N})° to (?:the )?main wall")
            actual = _amount(angle[1])
            return _fact(n, "angle_divisibility", f"angle={actual}", f"divisor={divisor[1]}",
                         truth=actual % _amount(divisor[1]) == 0)
    if _has(q, "angled wall", "before|after", "midpoint"):
        i, total = _read(rows, r"total run: ([0-9]{1,12})'-([0-9]{1,12})\"")
        n, pos = _read(rows, r"""begins @ ([0-9]{1,12})'-([0-9]{1,12})" from ([a-z]+-[0-9]{1,12})""")
        _one(rows, re.escape(pos[3]) + r" @ .+ = datum$")
        j, _ = _one(rows, r"^angle[d]? wall\b")
        length, offset = _inches(*total.groups()), _inches(*pos.groups()[:2])
        if j+1 == n and 0 <= offset <= length:
            return _compare("wall_midpoint", f"{i},{n}", offset, "below" if "before" in q else "above",
                            Decimal(length)/2, "inches")
    tie = re.search(rf"intervals of ({_Q}) inches or (less|more)", q)
    if tie and _has(q, "tie-in points"):
        n, m = _read(rows, rf'tie-ins every ({_N})" (vertical|horizontal)(?: \([a-z ]+\))?')
        if _has(q, "vertical|horizontal") and m[2] not in q:
            return
        return _compare("tie_interval", n, _amount(m[1]), "at most" if tie[2] == "less" else "at least",
                        _amount(tie[1]), "inches")
    if _has(q, "primary datum", "physical feature", "corner"):
        n, _ = _read(rows, r"[a-z]+-[0-9]{1,12} @ [ns][ew] corner(?: \([a-z ]+\))? = datum")
        return _fact(n, "physical_datum", "corner")
    opening = _has(q, "number of door openings", "equals or exceeds", "window openings")
    dimensions = _has(q, "opening widths", "feet and inches", "rather than decimal feet")
    if opening or dimensions:
        counts = {"window": 0, "door": 0}
        for n, text in rows:
            if not re.search(r"\b(?:window|door) openings?\b", text):
                continue
            match = re.fullmatch(r"(window|door) opening(?: #[0-9]{1,12})?", text)
            if not match or n >= len(rows):
                return
            width = re.fullmatch(r"""w: ([0-9]{1,12})'-([0-9]{1,12})"(?: \(rough\))?""", rows[n][1])
            if not width or _inches(*width.groups()) <= 0:
                return
            counts[match[1]] += 1
        if all(counts.values()):
            if opening:
                return _compare("opening_counts", "layout", counts["door"], "at least", counts["window"], "openings")
            return _fact("layout", "width_notation", f"count={sum(counts.values())}", "feet+inches")
    length = re.search(rf"\b({_Q}) feet ({_Q}) inches\b", q)
    if length and _has(q, "total horizontal distance|angled section", "wall"):
        if _has(q, "less than|greater than|at least|more than|at most|under|over"):
            return
        if "wall run" in q:
            i, observed = _read(rows, r"total run: ([0-9]{1,12})'-([0-9]{1,12})\"")
        elif "returning parallel" in q:
            i, observed = _read(rows, r"""run: ([0-9]{1,12})'-([0-9]{1,12})" then return parallel""")
        else:
            return
        feet, inches = map(_amount, length.groups())
        if feet % 1 == 0 and inches % 1 == 0 and 0 <= inches < 12:
            return _compare("dimension_run", i, _inches(*observed.groups()), "exactly", 12*feet+inches, "inches")
    if _has(q, "magnetic bearing", "quadrant", "northeast|northwest|southeast|southwest"):
        i, m = _read(rows, r"wall run: ([ns]) ([0-9]{1,2})°([0-9]{1,2})' ([ew]) \(magnetic\)")
        if 0 < int(m[2]) < 90 and int(m[3]) < 60:
            direction = ("north" if m[1] == "n" else "south") + ("east" if m[4] == "e" else "west")
            asked = re.findall("northeast|northwest|southeast|southwest", q)
            if len(asked) == 1:
                return _fact(i, "bearing_quadrant", f"direction={direction}", truth=direction == asked[0])


def _training(q, rows):
    if not _has(q, "training|participant|assessment|technical skill|curriculum|distribution"):
        return
    if "distribution" in q and _has(q, "it security", "recipient|routing"):
        section = _section(rows, "distribution:")
        n, _ = _one(section, r"^(?:original|copy): it security(?: & [a-z ]+)?$")
        return _fact(n, "department_distribution", "named_recipient")
    topics = re.search(rf"\b({_CMP}) ({_Q}) (?:distinct )?technical topics", q)
    if topics and "curriculum" in q:
        section = _section(rows, "training content covered")
        listed = {line for _, line in section if re.match(r"□ [a-z]", line)}
        if listed and len(listed) == len(section):
            return _compare("curriculum_topics", section[0][0], len(listed), topics[1], _amount(topics[2]), "items")
    breaks = re.search(rf"\b({_CMP}) ({_Q}) (?:documented )?break periods", q)
    if breaks and _has(q, "start", "end times"):
        stamp = r"(?:0?[1-9]|1[012]):[0-5][0-9] (?:am|pm)"
        first, _ = _read(rows, "start time: " + stamp)
        last, _ = _read(rows, "end time: " + stamp)
        if last <= first+1:
            return
        intervals = [s for _, s in rows[first:last-1]]
        if all(re.fullmatch(rf"break time: {stamp} - {stamp}(?: \([0-9]{{1,12}} min\))?", s) for s in intervals):
            return _compare("break_periods", first, len(intervals), breaks[1], _amount(breaks[2]), "intervals")
    component_limit = re.search(rf"({_CMP}) ({_Q}) technical skill components", q)
    per_student = re.search(rf"({_Q}) or more distinct technical skill components", q)
    highest = re.search(rf"highest (?:individual )?assessment score ({_CMP}) ({_Q}) points", q)
    perfect = _has(q, "at least one participant", "perfect score", "assessment")
    remedial = re.search(rf"remedial training is required for ({_Q}) or more participants", q)
    if not (component_limit or per_student or highest or perfect or remedial):
        return
    n, m = _read(rows, r"no\. \| name \| (.+) \| total score \| status")
    names = m[1].split(" | ")
    if len(set(names)) != len(names):
        return
    k, total = _read(rows, r"total participants: ([0-9]{1,5})")
    roster = [line.split(" | ")[:2] for j, line in rows[:k-1] if re.match(r"[0-9]{1,12} \| ", line)]
    grades = [line.split(" | ") for j, line in rows[n:] if re.match(r"[0-9]{1,12} \| ", line)]
    if (len(roster) != int(total[1]) or not roster or roster != [v[:2] for v in grades]
            or len(set(t[0] for t in roster)) != len(roster)):
        return
    points, maxima, statuses = [], [], []
    for row in grades:
        fields = row[2:-1]
        if (len(fields) != len(names)+1 or
                any(not re.fullmatch(r"[0-9]{1,6}/[1-9][0-9]{0,5}", t) for t in fields)):
            return
        pairs = [list(map(int, t.split("/"))) for t in fields]
        if any(actual > possible for actual, possible in pairs):
            return
        if [sum(values) for values in zip(*pairs[:-1])] != pairs[-1]:
            return
        points.append(pairs[-1][0])
        maxima.append(pairs[-1][1])
        statuses.append(row[-1])
    if component_limit:
        return _compare("graded_components", n, len(names), component_limit[1],
                        _amount(component_limit[2]), "components")
    if per_student and "each participant" in q:
        return _compare("per_participant_scores", n, len(names), "at least", _amount(per_student[1]), "components")
    if highest and len(set(maxima)) == 1:
        return _compare("maximum_raw_score", n, max(points), highest[1], _amount(highest[2]), "points")
    if perfect:
        count = sum(a == b for a, b in zip(points, maxima))
        return _fact(n, "perfect_subtotals", f"perfect={count}", truth=count >= 1)
    if remedial and set(statuses) == {"pass", "fail*"}:
        _one(rows, r"^\*remedial training scheduled for ")
        return _compare("remedial_count", n, statuses.count("fail*"), "at least", _amount(remedial[1]), "marked rows")


def _sales(q, rows):
    breakdown = _has(q, "sales totals", "product variant", "broken down")
    revenue = _has(q, "revenue", "sum of variant totals", "consistent")
    batch = _has(q, "recorded promotional sales", "single transaction batch")
    if breakdown or revenue or batch:
        n, _ = _read(rows, r"merchandise sales \(direct\):")
        j, totals = _read(rows, rf"total sales: ([0-9]{{1,6}}) units = \$({_N})")
        ledger = {}
        for _, line in rows[n:j-1]:
            if not line or line.startswith("product: "):
                continue
            m = re.fullmatch(rf"([a-z -]+) (?:flavor|variant): ([0-9]{{1,6}}) units @ \$({_N}) = \$({_N})", line)
            if not m or m[1] in ledger or int(m[2])*_amount(m[3]) != _amount(m[4]):
                return
            ledger[m[1]] = int(m[2]), _amount(m[4])
        if len(ledger) < 2 or sum(v[0] for v in ledger.values()) != int(totals[1]):
            return
        if breakdown:
            return _fact(n, "variant_sales", f"rows={len(ledger)}")
        if batch:
            i, _ = _read(rows, r"transaction batch: [a-z0-9-]*[0-9][a-z0-9-]*")
            if j < i < j+6:
                return _fact(i, "sales_batch", f"total_line={j}")
        if revenue:
            return _compare("sales_reconciliation", j, sum(v[1] for v in ledger.values()), "exactly",
                            _amount(totals[2]), "USD")
    reconcile = _has(q, "inventory reconciliation", "beginning count", "distributed", "damaged", "ending count")
    coupon = _has(q, "coupon distribution", "reconciled", "beginning count", "ending count")
    tracked = _has(q, "promotional materials", "distinct line items", "coupons", "brochures")
    consistent = _has(q, "inventory section", "consistent unit definitions", "each material")
    faster = _has(q, "printed materials", "higher rate than sample servings", "distributed")
    if not (reconcile or coupon or tracked or consistent or faster):
        return
    n, _ = _read(rows, "inventory reconciliation:")
    k, _ = _read(rows, r"merchandise sales \(direct\):")
    inventory = {}
    for j, line in rows[n:k-1]:
        if not line.startswith("beginning count:"):
            continue
        record = rows[j-1:j+3]
        expected = ("beginning count", "distributed to customers", "ending count", "damaged/unsalvageable")
        units, values = set(), []
        for (_, field), key in zip(record, expected):
            m = re.fullmatch(rf"{key}: ([0-9]{{1,6}})(?: ([a-z]+))?(?: \(.+\))?", field)
            if not m or (not m[2] and int(m[1]) != 0):
                return
            if m[2]:
                units.add(m[2])
            values.append(int(m[1]))
        if len(values) != 4 or len(units) != 1:
            return
        name = units.pop()
        if name in inventory or not re.search(r"\b"+name+r"\b", rows[j-2][1]):
            return
        inventory[name] = values
    if len(inventory) < 2:
        return
    balance = {item: beginning-distributed-ending-spoiled for item, (beginning, distributed, ending, spoiled)
               in inventory.items()}
    if consistent:
        return _fact(n, "inventory_units", f"verified={len(inventory)}")
    if reconcile:
        return _fact(n, "inventory_balances", *(f"{item}={b}" for item, b in balance.items()),
                     truth=all(b == 0 for b in balance.values()))
    if tracked and {"coupons", "brochures"} <= inventory.keys():
        return _fact(n, "inventory_separation", "distinct=coupons,brochures")
    if coupon and balance.get("coupons") == 0:
        return _fact(n, "coupon_balance", f"distributed={inventory['coupons'][1]}", "net=0")
    if faster and set(inventory) == {"coupons", "brochures", "cards", "cups"} and not any(balance.values()):
        paper = [sum(row[p] for item, row in inventory.items() if item != "cups") for p in (0, 1)]
        samples = inventory["cups"]
        if samples[0] > 0 and paper[0] > 0:
            higher = paper[1] > samples[1]
            if higher == (paper[1]*samples[0] > samples[1]*paper[0]):
                return _fact(n, "distribution_rate", f"printed={paper}", f"samples={samples[:2]}", truth=higher)


def _dispatch(q, rows):
    if _has(q, "equipment identification number", "recorded", "log"):
        i, _ = _read(rows, "equipment details")
        n, _ = _read(rows, r"asset tag: [a-z0-9-]*[0-9][a-z0-9-]*")
        if i < n <= i+8:
            return _fact(n, "asset_tag", "tag_with_digits")
    if _has(q, "physical location", "equipment", "building identifier", "room|area"):
        n, _ = _read(rows, r"installation location: building [a-z0-9-]+, (?:production line|room|bay|area) "
                           r"[a-z0-9-]+(?:, [a-z0-9 #,-]+)?")
        return _fact(n, "installation_location", "building+subdivision")
    if _has(q, "production capacity", "reduced", "equipment failure"):
        n, amt = _one(rows, rf"(?:^|\. )production running at ({_N})% capacity until unit return\.")
        _read(rows, r"destination: .+ repair center")
        val = _amount(amt[1])
        return _compare("reduced_capacity", n, val, "below", 100, "percent")
    rating = re.search(r"expressed in (horsepower|kilowatts) rather than (horsepower|kilowatts)", q)
    if rating and rating[1] != rating[2] and _has(q, "power rating", "drive"):
        n, spec = _read(rows, rf"rated capacity: ({_N}) *(hp|kw)(?:, [0-9]{{1,12}}vac)?")
        _read(rows, r"model: .+ drive")
        return _fact(n, "drive_unit", f"unit={spec[2]}", truth=(spec[2] == "hp") == (rating[1] == "horsepower"))
    if _has(q, "shipping plan", "repair facility", "destination"):
        n, _ = _read(rows, r"destination: [a-z0-9 .'&-]+ (?:repair center|repair facility)")
        j, _ = _one(rows, r"^shipped via: [a-z]")
        return _fact(n, "shipping_destination", f"shipment_line={j}")
    if _has(q, "parts", "labor", "fully covered", "warranty|service coverage"):
        n, m = _read(rows, rf"coverage: parts (?:&|and) labor covered ({_N})%(?:, no po required)?")
        _one(rows, r"^extended service agreement: active\b")
        percent = _amount(m[1])
        if percent <= 100:
            return _compare("parts_labor_rate", n, percent, "exactly", 100, "percent")


def _requisition(q, rows):
    if not _has(q, "siding|lumber|weather.protection|fastener|requisition|repair materials|screws"):
        return
    if _has(q, "requisition", "required lead time|needed by", "procurement"):
        i, due = _read(rows, rf"required on-site: ({_DATE})(?: \((?:am|pm) delivery\))?")
        j, sent = _read(rows, rf"date submitted: ({_DATE})")
        elapsed = (_day(due[1]) - _day(sent[1])).days
        if elapsed >= 0:
            return _fact(i, "procurement_deadline", f"submission={j}", f"lead_days={elapsed}")
    if _has(q, "siding", "number of replacement|quantities", "panels|pieces"):
        n, order = _read(rows, r"(?:[a-z]+ )?siding panels(?: \(as above\))?: ([0-9]{1,6}) (?:ea|pcs)")
        j, needs = _read(rows, r"qty: ([0-9]{1,6}) panels")
        if 0 < int(order[1]) == int(needs[1]):
            return _fact(n, "panel_quantity", f"requirement={j}", f"pieces={needs[1]}")
    length = re.search(rf"dimensions ({_CMP}) ({_Q}) feet in length", q)
    if length and _has(q, "siding panel"):
        n, m = _read(rows, r"""spec: ([0-9]{1,4})" x ([0-9]{1,4})' [a-z -]+ siding(?:, [a-z #()0-9]+)?""")
        if int(m[2])*12 > int(m[1]) > 0:
            return _compare("panel_length", n, int(m[2]), length[1], _amount(length[2]), "feet")
    if _has(q, "structural", "separate|separates", "exterior"):
        supply = _section(rows, r"materials - siding and trim:")
        framing = _section(rows, "structural materials:")
        k, _ = _one(supply, r"\bsiding panels\b")
        support = [i for i, s in framing if "lumber:" in s]
        if support:
            return _fact(k, "distinct_parts_sections", f"framing_lines={support}")
    threshold = re.search(rf"linear footage ({_CMP}) ({_Q}) feet", q)
    if _has(q, "structural lumber") and threshold:
        section = _section(rows, r"structural materials:")
        footage = []
        for i, s in section:
            if "lumber" in s:
                entry = re.fullmatch(r"[0-9]{1,12}x[0-9]{1,12} [a-z -]+ lumber: ([0-9]{1,5}) pcs? @ "
                                     r"([0-9]{1,5}) ft(?: \([a-z -]+\))?", s)
                if not entry:
                    return
                footage.append(int(entry[1])*int(entry[2]))
        if footage:
            return _compare("linear_lumber", section[0][0], sum(footage), threshold[1], _amount(threshold[2]), "feet")
    if _has(q, "screw fasteners", "rather than exclusively nails"):
        section = _section(rows, r"fasteners and hardware:")
        for i, s in section:
            if re.fullmatch(r'[0-9/-]+" [a-z -]+ screws(?: \([a-z ]+\))?: [1-9][0-9]* (?:lb|box|pcs).*', s):
                return _fact(i, "fastener_type", "positive_quantity=screws")
    if _has(q, "weather[ -]protection", "sheeting"):
        # Do not infer adequacy, area coverage, material properties or
        # availability from a positive order quantity.
        query = re.fullmatch(
            r"(?:(?:the )?(?:document|requisition|materials list) includes|"
            r"does the (?:document|requisition|materials list) include) "
            r"(?:(?:poly )?sheeting for (?:temporary )?weather[ -]protection|"
            r"materials for (?:temporary )?weather[ -]protection(?: during (?:the )?repair)?"
            r"(?: \(such as sheeting/tarping\))?(?: rather than relying only on permanent exterior finishes)?|"
            r"weather[ -]protection items(?: \(e\.g\., tarps/housewrap/poly sheeting\))?"
            r"(?: intended to keep the job site protected during repairs)?)", q)
        if not query:
            return
        section = _section(rows, r"weather protection:")
        n, sizes = _read(section, r"[1-9][0-9]{0,5} mil poly sheeting: ([1-9][0-9]{0,5}) ft x ([1-9][0-9]{0,5}) ft roll")
        area = int(sizes[1])*int(sizes[2])
        return _fact(n, "sheeting_roll", f"square_feet={area}")
    if _has(q, "requisition", "moisture barrier", "separate", "siding panels"):
        n, _ = _one(_section(rows, r"weather protection:"), r"\b(?:poly sheeting|house wrap):")
        j, _ = _one(_section(rows, r"materials - siding and trim:"), r"\bsiding panels\b")
        return _fact(n, "sheeting_section", f"siding_line={j}")


def _consumables(q, rows):
    if not _has(q, "supplies|supply|stock|inventory|scrubber|scrubbing machine|reorder|exhausted|cleaning product"):
        return
    if _has(q, "trash bags"):
        listed = re.fullmatch(
            r"(?:are trash bags|trash bags are) listed (?:among the items requiring|for) immediate reorder", q)
        inventory = re.fullmatch(
            r"(?:the (?:document|record) includes|does the (?:document|record) include) "
            r"inventory information for trash bags(?: or waste disposal supplies)?", q)
        if not (listed or inventory):
            return
        start, _ = _read(rows, r"depleted items requiring immediate reorder:")
        # Multiline item blocks can be separated by blank lines. A new
        # heading or an unrecognised block ends the authorized list.
        section = []
        for n, text in rows[start:]:
            if not text:
                continue
            if text.endswith(":") or re.match(r"^(?:notes?|summary|other|history|excluded|optional)\b", text):
                break
            if not re.match(r"^(?:current stock|location|reorder qty): ", text):
                if n >= len(rows) or not rows[n][1].startswith("current stock: "):
                    break
            section.append((n, text))
        n, _ = _read(section, r"(?:heavy-duty )?trash bags(?: \([^)]+\))?")
        if n < len(rows) and re.fullmatch(
                r"current stock: [0-9]{1,8} bags?(?: \(below [0-9]+-bag reorder point\))?", rows[n][1]):
            return _fact(n, "reorder_item", f"section_line={start}", "unit=bags")
        return
    if _has(q, "completely", "exhausted|depleted", "cleaning product|cleaning supplies"):
        depleted = [i for i, s in rows if re.fullmatch(r"current stock: empty(?: \(.+\))?", s)
                    and i > 1 and re.search(r"\bcleaner\b", rows[i-2][1])]
        if _has(q, "differentiate"):
            threshold = [i for i, s in rows if re.fullmatch(r"current stock: [1-9][0-9]* [a-z]+ \(below .+\)", s)]
            if depleted and threshold:
                return _fact(depleted[0], "inventory_levels", f"low_line={threshold[0]}", "empty+low")
        elif depleted and "at least one" in q:
            return _fact(depleted[0], "depleted_cleaner", "empty_stock")
    if _has(q, "floor cleaner", "specific quantity", "remaining", "stock"):
        n, _ = _read(rows, r"floor cleaner(?: concentrate)?(?: \([a-z ]+\))?")
        i, ratio = _read(rows[n:n+1], r"current stock: (?:approx\. )?([0-9]{1,12})/([1-9][0-9]*) bottles? left")
        return _fact(i, "stock_fraction", f"bottles={ratio[1]}/{ratio[2]}")
    if _has(q, "exhausted", "scrubbing pads|floor wax"):
        topic = "scrubbing pads" if "scrubbing pads" in q else "floor wax"
        section = _section(rows, "current inventory status:")
        n, data = _read(section, re.escape(topic) + r"(?: \([^)]+\))? - (.+)")
        if data[1] in ("depleted", "empty"):
            return _fact(n, "stock_exhaustion", "empty")
        if re.fullmatch(r"[1-9][0-9]*(?:/[1-9][0-9]*)? (?:gallons?|pads?) (?:remaining|left)(?: \([a-z ]+\))?", data[1]):
            return _fact(n, "stock_exhaustion", "positive_stock", truth=False)
    quantities = _has(q, "quantities", "numerically", "each requested supply")
    priorities = _has(q, "multiple categories", "supplies", "same priority")
    polish = _has(q, "replacement supplies", "wax", "floor")
    if quantities or priorities or polish:
        levels = {}
        for i, line in rows:
            header = re.fullmatch(r"supplies requested - priority: ([a-z]+)", line)
            if header:
                part = _section(rows, re.escape(line))
                labels = set()
                for j, request in part:
                    m = re.fullmatch(r"([a-z -]+)(?: \([^)]+\))? - qty: ([1-9][0-9]{0,5})", request)
                    if not m or m[1] in labels:
                        return
                    labels.add(m[1])
                levels[header[1]] = labels
        if not levels:
            return
        if quantities:
            return _fact("orders", "numeric_orders", f"item_count={sum(map(len, levels.values()))}")
        if polish and any("floor wax" in names for names in levels.values()):
            return _fact("orders", "wax_request", "floor wax")
        if priorities and any(len(v) > 1 for v in levels.values()):
            return _fact("orders", "shared_priority", f"largest_group={max(map(len, levels.values()))}")
    service = _has(q, "scrubber|mechanical equipment", "work order")
    intact = _has(q, "scrubbing machine", "fully operational", "maintenance concerns")
    if service or intact:
        n, _ = _one(_section(rows, r"equipment status:"), r"floor scrubber - needs maintenance - .+\(work order #[0-9]{1,12}\)")
        return _fact(n, "equipment_order", "maintenance_with_ticket", truth=bool(service))


def _printer(q, rows):
    if not _has(q, "printer|printing|specific job|report|technical support"):
        return
    if _has(q, "printer", "model", "asset|inventory"):
        part = _section(rows, "printer information")
        n, _ = _read(part, r"model: [a-z0-9 -]*[0-9][a-z0-9 -]*")
        i, _ = _read(part, r"asset tag: [a-z0-9-]*[0-9][a-z0-9-]*")
        return _fact(i, "printer_identity", f"model_line={n}")
    if _has(q, "redirected", "printing equipment", "failure"):
        n, _ = _one(rows, r"\bdocument was rerouted to printer [a-z0-9-]*[0-9][a-z0-9-]*\b")
        j, _ = _one(rows, r"\bprinting interrupted at page [0-9]{1,12} of [0-9]{1,12}\b")
        return _fact(n, "printer_redirect", f"interruption={j}")
    if _has(q, "specific job", "document", "when the error occurred"):
        n, m = _one(rows, r"\bprinting ([0-9]{1,12})-page [a-z -]+ document for [a-z -]+ when error occurred\.")
        return _fact(n, "job_identity", f"pages={m[1]}", "job+department")
    if _has(q, "technical support", "specific appointment time|service window"):
        n, when = _one(rows, r"\baccording to (?:it helpdesk|support), technician from [a-z ]+ scheduled for "
                      r"((?:1[0-2]|[1-9]):[0-5][0-9] (?:am|pm)) today\b")
        return _fact(n, "appointment_clock", f"scheduled={when[1]}")
    if _has(q, "printer", "first documented failure"):
        _read(rows, "printer error report")
        n, _ = _one(rows, r"\bprevious incident \([0-9/]+\) required technician visit\b")
        j, _ = _one(rows, r"\bthis is the (?:second|third) [a-z]+ error on this unit\b")
        return _fact(n, "earlier_incident", f"recurrence={j}", truth=False)


def _mail(q, rows):
    if not _has(q, "envelope|root cause|primary cause|maintenance request|recent incidents"):
        return
    _read(rows, "damaged envelope incident report")
    if _has(q, "contents", "compromised or damaged", "envelope failure"):
        n, _ = _one(rows, r"^contents remain intact\..+\bno loss of contents confirmed upon inspection\.")
        return _fact(n, "item_intact", "intact+no_loss", truth=False)
    if _has(q, "maintenance request", "operator initiated", "equipment"):
        n, _ = _one(rows, r"^submitted maintenance request #[a-z0-9-]+ for [a-z -]+ on [a-z0-9-]+$")
        return _fact(n, "maintenance_ticket", "submitted+device")
    if _has(q, "same batch", "additional envelopes", "tested"):
        n, m = _one(rows, r"\bexamined remaining envelopes .+ from same carton .+ \(([0-9]{1,12}) of ([0-9]{1,12}) checked\)")
        if 0 <= int(m[1]) <= int(m[2]) and int(m[2]) > 0:
            return _fact(n, "batch_check", f"checked={m[2]}")
    if _has(q, "recent incidents", "particular type or batch"):
        i, lot = _one(rows, r"\bthis is (?:the )?(?:second|third|fourth) incident involving lot ([a-z0-9-]+) stock")
        j, _ = _one(rows, rf"\blot: {re.escape(lot[1])}\b")
        return _fact(i, "lot_recurrence", f"same_lot={j}")
    if _has(q, "root cause|primary cause", "material|stock", "rather than"):
        n, _ = _one(rows, r"^primary cause (?:appears to be|is) defective envelope stock\.")
        lhs, _, rhs = q.partition("rather than")
        if "machine" in rhs and _has(lhs, "stock|material"):
            return _fact(n, "primary_attribution", "material")
        if "equipment" in lhs and "material" in rhs:
            return _fact(n, "primary_attribution", "material", truth=False)


# Numeric words consumed by a verified relation. Remove only one matching
# clause from the guard, leaving any additional condition subject to it.
_VERIFIED_CLAUSE = {
    # The breakdown reader checked two or more distinct itemized variants.
    "variant_sales": r"(?:instead of|rather than) (?:only )?(?:(?:giving|showing|listing) )?"
                     r"one (?:combined|aggregate) (?:sales |revenue )?(?:number|total)",
    # The reconciliation reader compared the exact monetary sums.
    "sales_reconciliation": r"exactly consistent with",
    # _read accepts one and only one reported transaction batch.
    "sales_batch": r"one (?:transaction )?batch (?:code|identifier|id)",
    # Both sides counted, left operand is doors. Preserve the direction.
    "opening_counts": r"number of door openings(?: (?:marked|shown|listed)(?: along the wall section)?)? "
                      r"equals or exceeds (?:the )?number of window openings",
    # The sections reader requires disjoint headings with independent rows.
    "distinct_parts_sections": r"(?:instead of|rather than) (?:combining|listing|grouping) "
                               r"(?:them|both) (?:under|in) one (?:entry|line|item)",
    "perfect_subtotals": r"at least one participant",
    "depleted_cleaner": r"at least one (?:type of )?cleaning product",
    "technical_retake": r"at least one (?:shot|take)",
}


def resolve(q, rows):
    if not q or len(q) > 500 or re.search(
            r"\b(?:not|never|incorrect|except|excluding|contrary|unless|if|assume|ignore|negate|should|would|"
            r"unrelated|inaccurate|undocumented|fewer|less likely|disregard|unconfirmed|missing from|none|neither|nor|absent from)\b", q):
        return
    if "without" in q and not _has(q, "fully operational", "maintenance concerns"):
        return
    # An explicit zero is valid only when the witness actually checks it.
    # A count, measurement or negation must never become mere field presence.
    result = (_attendance(q, rows) or _training(q, rows) or _layout(q, rows) or _setup_time(q, rows)
            or _sales(q, rows) or _dispatch(q, rows) or _requisition(q, rows)
            or _consumables(q, rows) or _printer(q, rows) or _mail(q, rows))

    if not result:
        return
    rule = result[1]
    if re.search(r"\bno\b", q):
        zero = {"attendance_grid": r"no blank days",
                "inventory_balances": r"no (?:leftover )?variance",
                "parts_labor_rate": r"no billable (?:labor|parts)"}
        if rule not in zero or re.search(r"\bno\b", re.sub(zero[rule], "", q, count=1)):
            return
    quantitative = {
        "absence_maximum", "setup_minutes", "common_frame_rate", "angle_divisibility",
        "tie_interval", "dimension_run", "curriculum_topics", "break_periods",
        "graded_components", "per_participant_scores", "maximum_raw_score", "remedial_count",
        "linear_lumber", "panel_length", "bearing_quadrant",
    }
    if rule not in quantitative:
        clause = _VERIFIED_CLAUSE.get(rule)
        neutral = re.sub(r"\b(?:" + clause + r")\b", " ", q, count=1) if clause else q
        if re.search(r"\b(?:[0-9]+|zero|one|two|three|four|five|six|seven|eight|nine|ten|twenty|"
                     r"hundred|thousand|exactly|at least|at most|more than|less than|equal to|"
                     r"under|over|exceeds?|above|below)\b|[<>≤≥]", neutral):
            return
    return result
