"""Evidence from ordinary reports with scoped tables, clocks and dimension checks.

Questions must match closed grammars. Readings from another section, duplicate
records, inconsistent ledgers and unsupported qualifiers remain unresolved.
All normalized rows are 1-based pairs supplied by records.propose.
"""
from fractions import Fraction
import re

from .records import _N, _Q, _CMP, _DATE, _CLOCK, _amount, _clock, _compare, _day
from .forms import _fact


def _all(rows, pattern):
    rx = re.compile(pattern)
    return [(n, match) for n, line in rows if (match := rx.fullmatch(line))]


def _sole(items):
    if len(items) != 1:
        raise ValueError("missing or conflicting readings")
    return items[0]


def _read(rows, pattern):
    return _sole(_all(rows, pattern))


def _window(rows, title, end):
    i, _ = _read(rows, title)
    j, _ = _read(rows, end)
    if i >= j:
        raise ValueError("out of order sections")
    return [(n, s) for n, s in rows if i < n < j and s and not re.fullmatch(r"[─=═-]{3,}", s)]


def _block(rows, title):
    """Require contiguous fields in a paragraph and stop at a heading."""
    i, _ = _read(rows, title)
    fields = []
    for n, s in rows:
        if n > i:
            if s.endswith(":") or (not s and fields):
                break
            if s:
                fields.append((n, s))
    return fields


def _interval(value, unit):
    """Do not conflate a calendar month with any number of days."""
    factor = {"month": 1, "year": 12, "day": 1, "week": 7, "minute": 1, "hour": 60}
    return _amount(value) * factor[unit.rstrip("s")]


def _hr(q, rows):
    validity = re.fullmatch(
        rf"(?:the )?eligible list(?: created from (?:an exam|examination results))? "
        rf"(?:remains active|is maintained|is valid) for ({_CMP}) ({_Q}) (months?|years?)"
        r"(?: before expiring| from the date it is established)?", q)
    if validity:
        i, field = _read(rows, rf"(?:.*[.] )?the eligible list(?: for this classification)? "
                         rf"(?:will )?(?:remain active|be valid|is valid) for ({_Q})(?: \(([0-9]{{1,3}})\))? "
                         r"(months?|years?)\.")
        if field[2] and _amount(field[1]) != int(field[2]):
            return
        return _compare("list_validity", i, _interval(field[1], field[3]), validity[1],
                        _interval(validity[2], validity[3]), "calendar months")
    phones = re.fullmatch(r"does the (?:document|faq) (?:provide|list) separate phone numbers for "
                          r"(?:exam|examination) inquiries (?:versus|and) benefits inquiries", q)
    hours = re.fullmatch(r"does the (?:document|faq) list office hours for the hr group that "
                         r"handles benefits (?:inquiries|questions)", q)
    if phones or hours:
        benefits = _block(rows, "for benefits questions:")
        if phones:
            exams = _block(rows, "for (?:exam|examination) questions:")
            number = r"phone: (\([0-9]{3}\) [0-9]{3}-[0-9]{4})"
            i, left = _read(exams, number)
            j, right = _read(benefits, number)
            return _fact(i, "department_phones", f"benefits_line={j}", "exam_vs_benefits", truth=left[1]!=right[1])
        _read(benefits, r"benefits (?:section|unit|office) - (?:human resources|hr)")
        days = "(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
        i, m = _read(benefits, rf"hours: {days}(?:-{days})?, {_CLOCK} - {_CLOCK}")
        start, end = _clock(*m.groups()[:3]), _clock(*m.groups()[3:])
        if start < end:
            return _fact(i, "benefits_hours", f"opens_min={start}", f"closes_min={end}")
    if re.fullmatch(r"(?:the )?dependent-add process includes a deadline(?: window)? for submitting "
                    r"(?:enrollment changes|documentation) after a qualifying event", q):
        i, val = _read(rows, r"(?:a: )?(?:yes[.] )?eligible dependents include [^.]+[.] documentation must "
                       r"be submitted within ([1-9][0-9]{0,2}) days of the qualifying event[.]")
        return _fact(i, "dependent_filing", f"days={val[1]}", "anchor=qualifying event")
    if re.fullmatch(r"technical terms like fte are accompanied by definitions or explanatory text "
                    r"within the document", q):
        i, _ = _read(rows, r".+\bfte \(full-time equivalent\) percentage[.]")
        return _fact(i, "glossed_abbreviation", "fte=full-time equivalent")
    rates = re.fullmatch(r"(?:for vacation, )?accrual rates increase at predefined service milestones"
                         r"(?: \(for example, after completing certain years of service\))?"
                         r" rather than staying constant throughout employment", q)
    parity = re.fullmatch(r"temporary employees receive the same vacation accrual rates as regular full-time employees", q)
    if rates or parity:
        schedule = _block(rows, r"(?:a: )?vacation accrual depends on (?:your )?employment status and years of service:")
        bands = _all(schedule, r"regular full-time employees \(([0-9]{1,2})(?:-([0-9]{1,2})|\+) years\): "
                     r"([0-9]{1,3}) days \(([0-9]{1,4}) hours\) annually")
        if len(bands) < 2 or any(b-a!=1 for (a,_),(b,_) in zip(bands,bands[1:])):
            return
        start = 0
        values = []
        for j, b in bands:
            if int(b[1]) != start or (b[2] and int(b[2]) < start) or not int(b[3]):
                return
            start = int(b[2])+1 if b[2] else None
            values.append((int(b[3]), int(b[4])))
        if start is not None or len({Fraction(h, d) for d, h in values}) != 1:
            return
        if rates and all(a[0] < b[0] for a,b in zip(values,values[1:])):
            return _fact(bands[0][0], "service_ladder", f"days_hours={values}")
        if parity:
            n, _ = _read(rows, r"(?:.+\. )?temporary employees .+ are not eligible for vacation accrual or health coverage\.")
            return _fact(n, "vacation_exclusion", f"regular_days={values[0][0]}", "temporary_excluded", truth=False)
    tier = re.fullmatch(
        r"(?:does the document present premium costs in a structured way that differentiates at least two tiers"
        r"(?: \(such as employee-only vs employee-plus-dependent\))?|"
        r"(?:when choosing among medical plans, )?does the document present different premium cost structures "
        r"depending on coverage level(?: \(employee-only vs employee-plus-dependent tiers\))? "
        r"rather than one flat premium)", q)
    if tier:
        plans = _all(rows, rf"[^()]+ \(employee-only monthly premium: \$({_N}); "
                     rf"employee \+ (?:family|dependents?): \$({_N})\)")
        if plans and all(_amount(m[1])!=_amount(m[2]) for _, m in plans):
            return _fact(plans[0][0], "premium_tiers", f"verified_pairs={len(plans)}", "monthly_same_plan")


def _editor(q, rows):
    duration = re.fullmatch(
        rf"(?:the )?(?:time estimate provided|estimated correction time) (?:is )?({_CMP}) ({_Q}) (minutes?|hours?)"
        r"(?: to implement all proposed corrections once a standardization approach is approved)?", q)
    contingency = re.fullmatch(r"(?:the )?correction plan is presented as contingent on editorial approval"
                               r"(?: of the proposed standardization approach)?", q)
    if duration or contingency:
        n, m = _read(rows, rf"estimated correction time: ({_N}) (minutes?|hours?) "
                     r"\(if editorial approves standardization(?: without further author review)?\)\.")
        if contingency:
            return _fact(n, "editorial_condition", "standardization requires approval")
        return _compare("correction_minutes", n, _interval(m[1], m[2]), duration[1],
                        _interval(duration[2], duration[3]), "minutes")
    topic = re.fullmatch(r"(?:the )?chapter under review focuses on ([a-z -]{3,65})", q)
    if topic:
        n, m = _read(rows, r"section: chapter [0-9]{1,4} \(([a-z -]+)\), pp\. [0-9]+-[0-9]+")
        if m[1]==topic[1]:
            return _fact(n, "chapter_topic", "title_exact_match")
    if re.fullmatch(r"(?:the )?capitalization inconsistency affects the term as it appears in figure captions", q):
        i, field = _read(rows, r'(?:secondary )?inconsistency: capitalization of "([a-z -]+)" in [a-z ]+')
        j, fig = _read(rows, r'figure [0-9.]+ caption, p\. [0-9]+: "([a-z -]+)" \((?:only )?first word capped\)')
        if i < j <= i+10 and fig[1].startswith(field[1]+" "):
            return _fact(j, "caption_capitalization", f"issue_line={i}")
    if re.fullmatch(r"(?:the )?(?:proofreader|editor) assigns an explicit correction priority level"
                    r"(?: \(e\.g\., high/medium/low or an equivalent label\))?(?: for resolving the inconsistencies)?", q):
        i, _ = _read(rows, "recommendations?:")
        n, m = _read(rows, r"priority: (low|standard|normal|high|urgent|medium)(?: \([^()]+\))?")
        if i < n <= i+2:
            return _fact(n, "editorial_priority", f"priority={m[1]}")
    disparate = re.fullmatch(
        r"(?:the )?documentation includes at least one cross-reference note indicating similar "
        r"hyphenation(?: \(or compound styling\))? problems were flagged in another chapter"
        r"(?: outside the one being qc'd)?", q)
    if disparate:
        n, m = _read(rows, r"section: chapter ([0-9]{1,4}) .+")
        j, other = _read(rows, r"cross-reference: similar hyphenation inconsistency flagged in chapter ([0-9]{1,4}) .+")
        if int(m[1]) != int(other[1]):
            return _fact(j, "cross_chapter", f"current={m[1]}", f"other={other[1]}")
    variants = re.fullmatch(
        rf"(?:the )?report (?:identifies|documents) ({_CMP}) ({_Q}) distinct formatting variants "
        r"(?:used for|of) the same (?:key )?compound term( appearing across multiple pages)?", q)
    most = re.fullmatch(rf"(?:the )?most frequently occurring variant of the compound term appears "
                        rf"({_CMP}) ({_Q}) times(?: in the chapter)?", q)
    counts = re.fullmatch(r"(?:the )?report provides per-variant frequency counts for each form of the compound term", q)
    if not (most or variants or counts):
        return
    i, styles = _read(rows, r'primary inconsistency affects the term (".+") throughout chapter ([0-9]{1,4})\.')
    terms = styles[1].split(" / ")
    if not all(re.fullmatch(r'"[a-z]+(?:[- ][a-z]+)*"', term) for term in terms):
        return
    if len(terms)!=3 or len({re.sub("[- ]", "", t) for t in terms})!=1:
        return
    forms = {"hyphenated" if "-" in t else "open" if " " in t else "closed":t.strip('"') for t in terms}
    if len(forms)!=3:
        return
    j, summary = _read(rows, r"frequency: ([0-9]{1,6}) instances total across the [0-9]+-page section\. "
                       r"breakdown: ([0-9]{1,6}) hyphenated, ([0-9]{1,6}) open form, ([0-9]{1,6}) closed form\.")
    total, *freq = map(int, summary.groups())
    if min(freq) <= 0 or sum(freq)!=total or i >= j:
        return
    if most:
        return _compare("maximum_frequency", j, max(freq), most[1], _amount(most[2]), "occurrences")
    if counts:
        return _fact(j, "term_breakdown", f"counts={freq}", f"verified_total={total}")
    if variants[3]:
        seen = set()
        pages = set()
        for line_no, text in rows:
            if i < line_no < j:
                entry = re.fullmatch(r'p\. ([0-9]+), .+: "(.+)" \((hyphenated|open|closed)(?:, [a-z ]+)?\)', text)
                if entry and forms[entry[3]] in entry[2]:
                    seen.add(entry[3])
                    pages.add(int(entry[1]))
        if seen!=forms.keys() or len(pages)<2:
            return
    return _compare("typographic_variants", f"{i},{j}", len(forms), variants[1], _amount(variants[2]), "forms")


def _calibration(q, rows):
    trays = re.fullmatch(rf"paper stock levels are documented for ({_CMP}) ({_Q}) (?:separate )?input trays", q)
    percent = re.fullmatch(r"(?:the )?remaining life of at least one maintenance component is expressed as a percentage", q)
    if trays or percent:
        readings = _window(rows, "consumable status at test start", r"target specifications(?: \(.+\))?")
        if percent:
            for n, s in readings:
                match = re.fullmatch(r"(?:[a-z]+ toner: [0-9]+% )?(fuser unit|drum|roller) life: "
                                     rf"({_N})% remaining", s)
                if match and _amount(match[2]) <= 100:
                    return _fact(n, "part_life", f"part={match[1]}", f"percent={match[2]}")
            return
        count = set()
        for n, s in readings:
            if "tray" in s:
                item = re.fullmatch(rf"(?:[a-z]+ toner: [0-9]+% )?paper tray ([0-9]{{1,4}})"
                                    rf"(?: \([a-z0-9 -]+\))?: ({_N}) sheets", s)
                if not item or int(item[1]) in count or _amount(item[2]) % 1:
                    return
                count.add(int(item[1]))
        if count:
            return _compare("tray_count", readings[0][0], len(count), trays[1], _amount(trays[2]), "trays")
    if re.fullmatch(r"(?:the )?validation testing includes printing multiple test copies, and "
                    r"the document states the exact number printed", q):
        part = _window(rows, "validation test results", "operator notes")
        i, copies = _read(part, r"test pattern prints: ([0-9]{1,5}) copies completed")
        return _compare("print_copies", i, int(copies[1]), "above", 1, "copies")
    if re.fullmatch(r"(?:the )?document identifies the operator by name or unique id who performed the calibration", q):
        i, field = _read(rows, rf"operator: ([a-z]+\.? [a-z'-]+) date: ({_DATE}) time: {_CLOCK}")
        j, sig = _read(rows, rf"operator signature: ([a-z]+\.? [a-z'-]+) time completed: {_CLOCK}")
        if field[1]==sig[1] and _clock(*field.groups()[2:]) <= _clock(*sig.groups()[1:]):
            return _fact(i, "operator_signed", f"signature_line={j}", f"date={_day(field[2])}")
    period = re.fullmatch(rf"(?:the )?document compares current measured values to a prior calibration session "
                          rf"that occurred within the last ({_Q}) (days?|weeks?)", q)
    trend = re.fullmatch(r"(?:the )?document flags at least one parameter with a directional trend"
                         r"(?: \(for example drifting higher/lower, worsening over time, or approaching a limit\))?", q)
    if period or trend:
        i, previous = _read(rows, rf"previous calibration comparison \(last session: ({_DATE})\)")
        j, current = _read(rows, rf"operator: [a-z .'-]+ date: ({_DATE}) time: {_CLOCK}")
        if j >= i:
            return
        delta = (_day(current[1])-_day(previous[1])).days
        if delta <= 0:
            return
        section = _window(rows, re.escape(previous[0]), "validation test results")
        for n, line in section:
            m = re.fullmatch(rf"([a-z]+) density trend: (decline|increase) ([+-])({_N}) "
                             rf"\(was ({_N}), now ({_N})\)", line)
            if m:
                diff = _amount(m[6]) - _amount(m[5])
                if (not diff or abs(diff) != _amount(m[4]) or (diff > 0)!=(m[3] == "+")
                        or (diff > 0)!=(m[2] == "increase")):
                    return
                if trend:
                    return _fact(n, "measured_trend", f"delta={diff}", f"direction={m[2]}")
                return _compare("calibration_gap", f"{i},{j},{n}", delta, "within",
                                _interval(period[1],period[2]), "days")
    speed = re.fullmatch(r"(?:the )?machine speed was (increased|decreased) from its previous setting "
                         r"during this calibration", q)
    if speed:
        n, old = _read(rows, rf"print speed drift: ([+-])({_N}) ppm (decline|increase) \(was ({_N}) ppm\)")
        j, current = _read(rows, rf"print speed dial: position [0-9]+ \(({_N}) ppm actual\)")
        change = _amount(current[1])-_amount(old[4])
        if (change and abs(change)==_amount(old[2]) and (change > 0)==(old[1]=="+")
                and (change>0)==(old[3]=="increase")):
            return _fact(j, "speed_change", f"reference_line={n}", f"delta_ppm={change}",
                         truth=(change>0)==(speed[1]=="increased"))
    within = re.fullmatch(r"did the positioning accuracy measurements fall within manufacturer-specified tolerances", q)
    spec = re.fullmatch(r"(?:the )?document includes manufacturer target specifications for both "
                        r"speed and positioning accuracy", q)
    adjustments = r"adjustment settings applied [-–] current session"
    if within or spec:
        limits = _window(rows, r"target specifications \(manufacturer standard[^()]*\)", adjustments)
        n, tol = _read(limits, rf"registration tolerance: ±({_N})mm front edge, ±({_N})mm side edge")
        if spec:
            j, value = _read(limits, rf"print speed(?: \([a-z]+\))?: ({_N}) ppm ± ({_N}) ppm")
            return _fact(n, "printer_spec", f"speed_line={j}", f"speed_ppm={value[1]}",
                         f"front_mm={tol[1]}", f"side_mm={tol[2]}")
        observed = _window(rows, "measured deviations from target", r"previous calibration comparison \(.+\)")
        facts, flags = [], []
        for label, maximum in zip(("front","side"),tol.groups()):
            i, value = _read(observed, rf"{label} edge registration: [+-]?({_N})mm \((within|out of) spec\)")
            ok = _amount(value[1]) <= _amount(maximum)
            if ok != (value[2]=="within"):
                return
            facts.append(f"line={i},{label}_abs_mm={value[1]},limit_mm={maximum}")
            flags.append(ok)
        return _fact(n, "registration_limits", *facts, truth=all(flags))
    if re.fullmatch(r"(?:the )?sheet documents at least one adjustment each to \(a\) a speed setting "
                    r"and \(b\) a temperature or voltage setting", q):
        settings = _window(rows, adjustments, "measured deviations from target")
        i, _ = _read(settings, rf"print speed dial: position [0-9]+ \({_N} ppm actual\)")
        n, temp = _read(settings, rf"fuser temperature: ({_N})°c \((increased|decreased) from ({_N})°c\)")
        change = _amount(temp[1])-_amount(temp[3])
        if change and (temp[2]=="increased")== (change>0):
            return _fact(i, "speed_temperature", f"temperature_line={n}", f"delta_c={change}")


def _turning(q, rows):
    # A single spindle field in a named operation applies across its passes
    # only when no pass-specific spindle settings are present.
    speed = re.fullmatch(
        rf"(?:the )?(?:spindle speed for (?:the )?rough turning(?: operation)?|rough turning spindle speed) "
        rf"({_CMP}) ({_Q}) (?:rpm|revolutions per minute)", q)
    ratio = re.fullmatch(
        r"(?:the )?spindle speed for finish turning is (at least|at most|exactly) (double|triple) "
        r"the speed used for rough turning", q)
    equal = re.fullmatch(r"is the same spindle rpm specified for both the rough turning pass and "
                         r"the finish turning pass( on the pre-hardened alloy steel)?", q)
    feed = re.fullmatch(r"does (?:the finish pass utilize a different feed rate than the rough pass for turning operations|"
                        r"the card specify different feed rates for roughing versus finishing on at least one cutting operation)", q)
    insert = re.fullmatch(r"(?:the )?same insert type is specified for both roughing and finishing operations|"
                          r"is the same tool insert geometry used for both roughing and finishing operations", q)
    if speed or ratio or equal or feed or insert:
        section = _block(rows, r"op [0-9]+(?: & [0-9]+)? - turning")
        i, rates = _read(section, rf"feed: ({_N}) ipr rough, ({_N}) ipr finish")
        rough, finish = map(_amount, rates.groups())
        if min(rough, finish) <= 0:
            return
        if feed:
            return _fact(i, "pass_feeds", f"rough_ipr={rough}", f"finish_ipr={finish}", truth=rough!=finish)
        if insert:
            j, tool = _read(section, r"tool: ([a-z]{4}) [0-9]{2,5} insert \(t-[0-9]+ position\)")
            if sum("tool:" in s for _, s in section)==1 and sum("insert" in s for _, s in rows)==1:
                return _fact(j, "shared_insert", f"turning_passes={i}", f"type={tool[1]}")
            return
        if equal and equal[1]:
            _read(rows, r"material: [0-9]+ alloy steel, pre-hardened(?: \([0-9 -]+rc\))?")
        spindle = [(n, line) for n, line in section if "spindle" in line]
        j, values = _read(spindle, rf"spindle: ({_N}) rpm(?: rough, ({_N}) rpm finish)?")
        if len(spindle) != 1:
            return
        a, b = _amount(values[1]), _amount(values[2] or values[1])
        if min(a,b)<=0:
            return
        if speed:
            return _compare("rough_speed", j, a, speed[1], _amount(speed[2]), "rpm")
        factor = {"double": 2, "triple": 3}[ratio[2]] if ratio else 1
        return _compare("pass_speeds", j, b, ratio[1] if ratio else "exactly", factor*a, "rpm")
    if re.fullmatch(r"(?:the )?raw material for this part is pre-hardened alloy steel", q):
        n, _ = _read(rows, r"material: [0-9]+ alloy steel, pre-hardened(?: \([0-9 -]+rc\))?")
        return _fact(n, "stock_condition", "alloy steel", "pre-hardened")
    code = re.fullmatch(r"are ([a-z]{4})-style inserts specified for any operation", q)
    if code:
        n, _ = _read(rows, rf"tool: {code[1]} [0-9]+ insert \(t-[0-9]+ position\)")
        return _fact(n, "insert_designation", f"type={code[1]}")
    if re.fullmatch(r"(?:the )?card identifies the hydraulic component by a unique part number and a part name", q):
        n, _ = _read(rows, r"part: pn [a-z0-9-]*[0-9][a-z0-9-]* \| hydraulic [a-z -]+")
        return _fact(n, "component_identity", "part_number+hydraulic_name")
    turret = re.fullmatch(rf"(?:the )?part requires ({_CMP}) ({_Q}) distinct turret positions "
                          r"during the complete machining sequence", q)
    if turret:
        sections = _all(rows, r"op [0-9]+(?: & [0-9]+)? - [a-z ]+")
        positions = []
        for _, op in sections:
            _, tool = _read(_block(rows, re.escape(op[0])), r"tool: .+ \(t-([0-9]{1,3})(?: position)?\)")
            positions.append(int(tool[1]))
        if positions and len(positions)==sum(s.startswith("tool:") for _,s in rows):
            return _compare("turret_positions", sections[0][0], len(set(positions)),
                            turret[1], _amount(turret[2]), "positions")
    if re.fullmatch(r"(?:the )?documented manufacturing sequence begins with a facing operation "
                    r"on the raw stock before any turning or drilling steps", q):
        part = _block(rows, "operation sequence:")
        if part and re.fullmatch(r"face (?:front|rear) end",part[0][1]) and any(
                re.match(r"(?:turn |center drill )", s) for _, s in part[1:]):
            _read(rows, "op 1 - facing")
            return _fact(part[0][0], "sequence_start", "facing","followed_by_turn_or_drill")


def _training(q, rows):
    """Reconcile Q1+Q2 per-category figures against the balances and total."""
    category = r"([a-z]+(?: [a-z]+){0,3})"
    table = re.fullmatch(r"for each (?:named )?training category, the document provides the same set of metrics: "
                         r"actual spend, budgeted spend, and variance", q)
    volume = re.fullmatch(r"are participant volumes at mid-?year higher than projected in more training categories "
                          r"than they are lower than projected", q)
    efficient = re.fullmatch(r"at least one training category experienced lower-than-budgeted per-participant costs "
                             r"despite increased enrollment", q)
    depleted = re.fullmatch(r"the report calculates remaining funds for every training category and shows at least one "
                            r"category with zero or negative remaining budget", q)
    band = re.fullmatch(rf"(?:at mid-?year, )?at least half of the training categories are tracking within "
                        rf"(?:a narrow variance band \(for example, within )?±({_N})% of budget\)?", q)
    per = re.fullmatch(rf"(?:at mid-?year, )?the per-participant cost for {category} training is (lower|higher) than "
                       r"its budgeted per-participant rate", q)
    ahead = re.fullmatch(rf"are {category} training participant volumes (ahead of|below) their "
                         r"(?:original )?projections at mid-?year", q)
    reach = re.fullmatch(rf"{category} training is reaching (fewer|more) employees than projected at mid-?year", q)
    both = re.fullmatch(rf"{category} training shows both (higher|lower) enrollment and (higher|lower) "
                        r"per-participant costs than budgeted", q)
    share = re.fullmatch(rf"{category} training has spent a (larger|smaller) share of its annual budget "
                         rf"by mid-?year than {category} has", q)
    comparison = re.fullmatch(rf"does the report state whether participation is trending above projection "
                              rf"for {category} training at mid-?year", q)
    query = per or ahead or reach or both or share or comparison
    if not (table or volume or efficient or depleted or band or query):
        return

    last = r"remaining budget availability(?: \([a-z]+ [-–] [a-z]+ [0-9]{4}\))?"
    total = rf"total available: \$({_N})(?: \({_N}% of annual budget\))?"
    main = _window(rows, "budget variance by training category", last)
    remaining = _window(rows, last, total)
    _, check = _read(rows, total)
    groups = _all(remaining, rf"([a-z &-]+): \$({_N})")
    if len(groups) != len(remaining) or not groups:
        return
    if sum(_amount(m[2]) for _,m in groups) != _amount(check[1]):
        return
    parsed = {}
    for k, (_, m) in enumerate(groups):
        # Require every named account and its numeric fields in the same order.
        i, _ = _read(main, re.escape(m[1]))
        end = (_read(main, re.escape(groups[k+1][1][1]))[0] if k+1<len(groups) else main[-1][0]+1)
        block = [(n,s) for n,s in main if i<n<end]
        a, allocation = _read(block, rf"annual budget allocation: \$({_N})")
        b, projected = _read(block, rf"q1-q2 projected: \$({_N})(?: \({_N}% of annual(?: [–-] [a-z ]+)?\))?")
        c, actual = _read(block, rf"q1-q2 actual: \$({_N})")
        d, variance = _read(block, rf"variance: ([+-])\$({_N}) \({_N}% (under|over) budget\)")
        e, people = _read(block, rf"participants: ({_N})(?: trained| new hires)? vs\. ({_N}) projected"
                          rf"(?: \({_N}% of target\))?")
        annual, plan, spent = (_amount(f[1]) for f in (allocation, projected, actual))
        enroll, target = map(_amount, people.groups())
        if (m[1] in parsed or not i<a<b<c<d<e or min(plan, target, annual, enroll)<=0 or
                enroll%1 or target%1 or annual-spent!=_amount(m[2]) or not spent-plan or
                abs(spent-plan)!=_amount(variance[2]) or (spent>plan)!=(variance[1]=="+") or
                (spent>plan)!=(variance[3]=="over")):
            return
        parsed[m[1]] = (i, annual, plan, spent, enroll, target)
    for prefix in ("annual budget allocation:", "q1-q2 projected:", "q1-q2 actual:", "variance:", "participants:"):
        if sum(s.startswith(prefix) for _,s in main)!=len(parsed):
            return
    facts = tuple(f"line={i},annual={a},projected={p},spent={s},participants={e},expected={t}"
                  for i,a,p,s,e,t in parsed.values())
    if query:
        def find(name):
            return _sole([v for k,v in parsed.items() if set(name.split()) <= set(k.split())])
        i, a, p, s, e, t = find(query[1])
        if per:
            diff = Fraction(s)/int(e) - Fraction(p)/int(t)
        elif ahead or reach:
            diff = e-t
        elif both:
            diff = e-t
            if not ((s*t > p*e) if both[3]=="higher" else (s*t < p*e)):
                diff = 0
        elif share:
            j, a2, _, s2, _, _ = find(share[3])
            if i==j:
                return
            diff = Fraction(s)/Fraction(a) - Fraction(s2)/Fraction(a2)
        else:
            return _fact(i, "training_vs_plan", *facts)
        truth = diff>0 if query[2] in {"higher", "more", "ahead of", "larger"} else diff<0
        return _fact(i, "training_comparison", *facts, truth=truth)
    values = parsed.values()
    if volume:
        truth = sum(int(e>t)-int(e<t) for *_,e,t in values)>0
    elif efficient:
        truth = any(e>t and Fraction(s)*int(t)<Fraction(p)*int(e) for _,a,p,s,e,t in values)
    elif depleted:
        truth = any(s>=a for _,a,p,s,e,t in values)
    elif band:
        truth = 2*sum(abs(s-p)*100<=_amount(band[1])*p for _,a,p,s,e,t in values)>=len(parsed)
    else:
        truth = True
    return _fact(main[0][0], "training_totals", *facts, truth=truth)


def _marketing(q, rows):
    visibility = re.fullmatch(r"(?:did organic search visibility (increase|decrease)|"
                              r"organic search visibility (improved|declined)) compared to ([a-z]+ [0-9]{4})", q)
    lost = re.fullmatch(r"were any keyword ranking positions (lost|gained) compared to the previous month", q)
    platform = re.fullmatch(r"([a-z/]+) accounted for the (highest|lowest) mention volume among "
                            r"all social platforms tracked", q)
    measure = re.fullmatch(r"are aided and unaided recognition reported as distinct measures "
                           r"rather than combined into a single awareness number", q)
    awareness = re.fullmatch(rf"did (aided|unaided) brand awareness (surpass|exceed|fall below) ({_N})% "
                             r"among surveyed decision-makers", q)
    competitors = re.fullmatch(rf"the competitive section provides a share-of-voice percentage for our brand and "
                               rf"({_CMP}) ({_Q}) rivals for the same time window", q)
    if not (visibility or lost or platform or measure or awareness or competitors):
        return
    i, _ = _read(rows, "monthly marketing metrics report")
    _, header = _read([(n, s) for n, s in rows if n == i + 1], r"([a-z0-9 &]+) - ([a-z]+) ([0-9]{4})")
    current = _day(f"{header[2]} 1 {header[3]}")
    if visibility:
        previous = _day(visibility[3].replace(" ", " 1 "))
        if (current.year - previous.year)*12 + current.month - previous.month != 1:
            return
        n, delta = _read(rows, rf"organic visibility score: ({_N})% \(([+-])({_N})% mom\)")
        if _amount(delta[1]) > 100 or not _amount(delta[3]):
            return
        return _fact(n, "organic_change", f"delta={delta[2]}{delta[3]}%", f"prior_month={previous}",
                     truth=(delta[2]=="+")==((visibility[1] or visibility[2]) in {"improved","increase"}))
    if lost:
        ranks = _block(rows, "priority keywords:")
        for n, text in ranks:
            item = re.fullmatch(r'"[^"]+" - position ([1-9][0-9]*) \(([↑↓])([1-9][0-9]*) from ([a-z]+)\)', text)
            if not item or item[2]!=("↓" if lost[1]=="lost" else "↑"):
                continue
            month = "sep" if item[4]=="sept" else item[4]
            prior = _day(f"{month} 1 {current.year - (current.month==1)}")
            if prior.month!=(current.month-2)%12+1:
                continue
            earlier = int(item[1]) + (1 if item[2]=="↑" else -1)*int(item[3])
            if earlier>0:
                return _fact(n, "ranking_direction", f"position={item[1]}", f"previous_position={earlier}")
    if measure or awareness:
        survey = _block(rows, r"brand tracking survey \(fielded [a-z]+ [0-9]+-[0-9]+, "
                        r"n=[1-9][0-9]* (?:b2b )?decision makers\):")
        facts = {}
        for label in ("aided", "unaided"):
            n, m = _read(survey, rf"{label} brand awareness: ({_N})%(?: \([↑↓]{_N}% from q[1-4] survey\))?")
            facts[label] = _amount(m[1])
            if facts[label]>100:
                return
        if measure:
            return _fact(n, "recognition_split", *(f"{label}={value}%" for label,value in facts.items()))
        return _compare("awareness", survey[0][0], facts[awareness[1]],
                        "below" if awareness[2]=="fall below" else "above", _amount(awareness[3]), "%")
    if competitors or platform:
        if competitors:
            title = r"share of voice vs\. competitors:"
            pattern = rf"([a-z0-9 &]+): ({_N})%"
            total = 100
        else:
            title = rf"total brand mentions: ({_N})(?: \([↑↓]{_N}% mom\))?"
            _, m = _read(rows, title)
            total = _amount(m[1])
            pattern = rf"([a-z/]+): ({_N})"
        items = _block(rows, title)
        values = {m[1]:_amount(m[2]) for _,m in _all(items, pattern)}
        if not items or len(values)!=len(items) or sum(values.values())!=total:
            return
        if competitors and header[1] in values:
            del values[header[1]]
            values.pop("others", None)
            return _compare("competitor_count", items[0][0], len(values), competitors[1],
                            _amount(competitors[2]), "named rivals")
        if platform and platform[1] in values and not any(v%1 for v in values.values()):
            extreme = (max if platform[2]=="highest" else min)(values.values())
            if list(values.values()).count(extreme)==1:
                return _fact(items[0][0], "social_volume", f"count={values[platform[1]]}", f"extreme={extreme}",
                             f"total={total}", truth=values[platform[1]]==extreme)


def resolve(q, rows):
    if len(q)>500 or not rows:
        return
    try:
        return (_hr(q, rows) or _editor(q, rows) or _calibration(q, rows)
                or _turning(q, rows) or _training(q, rows) or _marketing(q, rows))
    except (ValueError, ArithmeticError):
        return
