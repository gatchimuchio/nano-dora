"""Read closed, typed fields and reconcile totals on work records.

Field positions are immaterial. Conflicting readings, unit errors, an
incomplete tally or a tie between interpretations never create a witness.
"""
from collections import Counter
import re

from .records import _amount, _compare, _one, _relation, _N, _Q, _CMP


def _read(rows, pattern):
    """Match a whole record line, never an embedded hypothetical."""
    return _one(rows, "^(?:" + pattern + ")$")


def _fact(n, rule, *facts, truth=True):
    return truth, rule, (f"line={n}",) + facts


def _tallies(q, rows):
    # Reconcile all grades, including salvage/scrap lines outside color groups.
    pair = re.fullmatch(
        r"(?:the sheet records that )?(premium|standard|below-standard)(?:[ -]grade)? pieces "
        r"(?:are recorded as more numerous than|outnumber) "
        r"(premium|standard|below-standard)(?:[ -]grade)? pieces", q)
    pct = re.fullmatch(
        rf"(?:the )?(?:total )?count of below-standard pieces(?: across all color groups)? "
        rf"represents ({_CMP}) ({_Q})% of (?:the )?(?:entire )?(?:incoming )?lot", q)
    number = re.fullmatch(rf"(?:the )?(premium|standard|below-standard) grade count is "
                          rf"(?:recorded as )?({_CMP}) ({_Q}) pieces", q)
    grades = re.fullmatch(rf"({_CMP}) ({_Q}) quality grades (?:were|are) used to classify pieces "
                          r"within at least one color group", q)
    total = re.fullmatch(r"(?:the )?total piece count(?: across all categories and grades)? "
                         r"is documented (?:on|in) the (?:tally )?sheet", q)
    if not (pair or pct or number or grades or total):
        return
    k, recorded = _read(rows, r"total pieces sorted: ([0-9]{1,8})")
    expected = int(recorded[1])
    entries, amounts = [], Counter()
    names = ("premium grade", "standard grade", "below standard")
    for i, row in rows:
        if not re.search(r"\.{2,}|\bpcs\)$", row):
            continue
        m = re.fullmatch(r"(premium grade|standard grade|below standard|salvageable|scrap bin) "
                         r"\.{2,} ([i ]+) \(([0-9]{1,7}) pcs\)", row)
        if not m or m[2].count("i") != int(m[3]):
            return
        key = m[1].removesuffix(" grade").replace(" ", "-")
        amounts[key] += int(m[3])
        if m[1] in names:
            entries.append((m[1], int(m[3])))
    if not entries or len(entries) % len(names) or sum(amounts.values()) != expected:
        return
    if tuple(n for n, _ in entries) != names * (len(entries)//len(names)):
        return
    facts = (f"total={expected}", "verified=tally marks + row counts + grand total")
    if pair and pair[1] != pair[2]:
        return _fact(k, "grade_comparison", *facts, *(f"{j}={amounts[j]}" for j in pair.groups()),
                     truth=amounts[pair[1]] > amounts[pair[2]])
    if number:
        return _compare("grade_count", k, amounts[number[1]], number[2], _amount(number[3]), "pieces")
    if pct and expected:
        return _compare("grade_percent", k, amounts["below-standard"] * 100,
                        pct[1], _amount(pct[2]) * expected, "pieces x percent")
    if grades:
        counts = [sum(x > 0 for _, x in entries[j:j+3]) for j in range(0, len(entries), 3)]
        return _fact(k, "grades_per_group", *facts, f"counts={counts}",
                     truth=any(_relation(grades[1], x, _amount(grades[2])) for x in counts))
    if total:
        return _fact(k, "verified_tally", *facts)


def _goods(q, rows):
    amount = re.fullmatch(rf"(?:the )?bolt contains ({_CMP}) ({_Q}) (yards?|meters?) of fabric", q)
    integral = re.fullmatch(r"is the (?:total )?yardage on the bolt stated as a whole number"
                            r"(?: \(no decimals or fractions\))?", q)
    if amount or integral:
        n, length = _read(rows, rf"(?:full )?bolt(?: length)?:? (?:- )?({_N}) (yards?|meters?)")
        unit = length[2].rstrip("s")
        if amount and amount[3].rstrip("s") == unit:
            return _compare("bolt_length", n, _amount(length[1]), amount[1], _amount(amount[2]), unit)
        if integral and unit == "yard":
            return _fact(n, "whole_yardage", f"yards={length[1]}", truth="." not in length[1])
    width = re.fullmatch(r"(?:the )?(?:fabric )?width(?: measurement)? is expressed in "
                         r"(inches|centimeters) rather than (inches|centimeters)", q)
    if width and width[1] != width[2]:
        n, m = _read(rows, rf"(?:fabric )?width: ({_N}) (inches|centimeters|cm|in)")
        unit = "inches" if m[2] in {"in", "inches"} else "centimeters"
        return _fact(n, "width_unit", f"unit={unit}", truth=unit == width[1])
    blend = re.fullmatch(r"does the (?:material |fabric )?composition indicate a blend of "
                         r"(?:two or more|multiple) fiber types", q)
    synthetic = re.fullmatch(r"(?:the )?(?:material |fabric )?composition includes synthetic fibers", q)
    composition = re.fullmatch(r"(?:the )?label lists (?:the )?(?:fabric's )?fiber content as "
                               rf"percentages that sum to (?:exactly )?({_N})%", q)
    if blend or synthetic or composition:
        natural = {"cotton", "silk", "linen", "wool", "hemp"}
        artificial = {"polyester", "nylon", "spandex", "acrylic", "elastane"}
        part = r"(" + _N + r")% (" + "|".join(sorted(natural | artificial)) + ")"
        n, m = _one(rows, r"^.*[0-9]% [a-z].*$")
        line = m[0]
        if not re.fullmatch(r"(?:fiber content: )?" + part + r"(?:[,/] *" + part +
                            r")*(?: (?:poplin|woven|knit|denim))?(?: fabric)?", line):
            return
        parts = re.findall(part, line)
        names = {name for _, name in parts}
        if len(parts) != len(names) or min(_amount(v) for v, _ in parts) <= 0:
            return
        net = sum(_amount(v) for v, _ in parts)
        if composition:
            return _compare("fiber_sum", n, net, "exactly", _amount(composition[1]), "percent")
        if net == 100:
            return _fact(n, "fiber_blend" if blend else "synthetic_content", f"total={net}",
                         f"fibers={','.join(sorted(names))}",
                         truth=len(names) >= 2 if blend else bool(names & artificial))
    once = re.fullmatch(r"(?:the )?(?:item |identification )?code appears exactly once on the label"
                        r"(?:, avoiding duplicates [a-z ]+)?", q)
    length = re.fullmatch(rf"does the (?:item |identification )?code ({_CMP}) ({_Q}) characters(?: in length)?", q)
    if once or length:
        n, m = _read(rows, r"item code: ([a-z0-9]+(?:[-/][a-z0-9]+)*)")
        if once:
            count = sum(len(re.findall(r"(?<![\w/-])" + re.escape(m[1]) + r"(?![\w/-])", line))
                        for _, line in rows)
            return _compare("item_occurrences", n, count, "exactly", 1, "occurrences")
        limits = [len(m[1]), sum(c.isalnum() for c in m[1])]
        tests = {_relation(length[1], v, _amount(length[2])) for v in limits}
        if len(tests) == 1:
            return _fact(n, "item_length", f"lengths={limits}", truth=tests.pop())


def _maintenance(q, rows):
    wear = re.fullmatch(rf"(?:was )?(?:the )?wear measured on the tool's flank face ({_CMP}) ({_N}) inches", q)
    if wear:
        n, m = _one(rows, rf'\bflank wear ({_N})(?:"| inches)(?:,|\.$|$)')
        if not re.search(r"\b(no|not|possible|limit|target|if|hypothetical)\b", rows[n-1][1]):
            return _compare("flank_wear", n, _amount(m[1]), wear[1], _amount(wear[2]), "in")
    rpm = re.fullmatch(rf"(?:was )?(?:the )?spindle speed during verification testing (?:set )?({_CMP}) ({_Q}) rpm", q)
    if rpm:
        i, _ = _read(rows, r"(?:post-service )?verification(?: testing)?:")
        n, m = _one(rows, rf"(?:^|/ )(?:spindle )?speed: ({_N}) rpm(?: /|$)")
        if i < n <= i + 4:
            return _compare("verification_rpm", n, _amount(m[1]), rpm[1], _amount(rpm[2]), "rpm")
    if re.fullmatch(r"(?:the )?(?:lathe )?machine (?:id|identification number) contains "
                    r"(?:letters as well as digits|both letters and digits)", q):
        n, m = _read(rows, r"machine id: ([a-z0-9/-]+)(?: \(([^)]+)\))?")
        val = m[1]
        if "lathe" in q and "lathe" not in m[0]:
            return
        if re.search("[0-9]", val):
            return _fact(n, "machine_id_format", "digits=true", truth=bool(re.search("[a-z]", val)))
    prefix = re.fullmatch(r"(?:the )?tool's stock (?:id|identification number) begins with a letter prefix", q)
    typed = re.fullmatch(r"(?:the )?(?:record|document) identifies the tool by both a tool type and a "
                         r"stock identification (?:code/number|code|number)", q)
    if prefix or typed:
        n, m = _read(rows, r"tool (?:id/)?stock (?:#|number|id): ([a-z0-9/-]+)(?: \([^)]+\))?")
        if not re.search("[0-9]", m[1]):
            return
        if prefix:
            return _fact(n, "stock_prefix", "stock-code", truth=m[1][0].isalpha())
        i, _ = _read(rows, r"tool (?:type|replaced): [a-z0-9 -]+ (?:tool|insert|cutter|bit)(?: - [a-z -]+)?")
        return _fact(n, "typed_stock", f"tool_type_line={i}")


def _service(q, rows):
    water = re.fullmatch(r"(?:did the attendant add|did the service require adding|the attendant added) "
                         rf"({_CMP}) ({_Q}) (?:liters?|litres?)(?: \(or an equivalent unit threshold\))? "
                         r"of (?:potable )?water(?: to the aircraft tanks| according to the recorded quantity)?", q)
    if water:
        n, m = _read(rows, rf"water quantity (?:added|loaded): ({_N}) (?:liters?|litres?|l)")
        return _compare("water_added", n, _amount(m[1]), water[1], _amount(water[2]), "litres")
    if re.fullmatch(r"(?:the )?water tank capacity reached 100% after servicing was completed", q):
        n, m = _read(rows, r"post-service verification: (full|partial) capacity achieved(?:, no overflow)?")
        _read(rows, r"water quantity (?:added|loaded): [0-9.]+ (?:liters?|litres?|l)")
        return _fact(n, "post_fill", f"capacity={m[1]}", truth=m[1] == "full")
    if re.fullmatch(r"(?:the )?task outcome is marked as [“\"]([a-z]+)[”\"] rather than "
                    r"any alternative status(?: \(e\.g\., [a-z ,]+\))?", q):
        wanted = re.search(r"[“\"]([a-z]+)[”\"]", q)[1]
        n, m = _read(rows, r"task status: ((?:[☑☒☐] [a-z ]+)+)")
        items = re.findall(r"([☑☒☐]) ([a-z ]+)", m[1])
        selected = [s.strip() for mark, s in items if mark != "☐"]
        options = {s.strip() for _, s in items}
        if len(selected) == 1 and wanted in options and len(options) == len(items) >= 2:
            return _fact(n, "status_checkbox", f"checked={selected[0]}", truth=selected[0] == wanted)
    if re.fullmatch(r"(?:the )?completion timestamp is documented down to a precise time-of-day, not just a date|"
                    r"does the (?:document|record) provide a timestamp \(or time window\) showing when "
                    r"the (?:potable-water )?service was completed", q):
        n, m = _one(rows, r"\btime completed: ((?:[01][0-9]|2[0-3]):[0-5][0-9])(?: utc|z)?$")
        if "potable-water" in q:
            _read(rows, r"service performed: potable water [a-z ]+")
        return _fact(n, "completion_clock", f"time={m[1]}")


def _inventory(q, rows):
    quantity = re.fullmatch(rf"(?:the )?total number of ([a-z-]+) units loaded(?: for the mission)? "
                            rf"({_CMP}) ({_Q})", q)
    present = re.fullmatch(r"is the total quantity of ([a-z-]+) units prepared for deployment "
                           r"recorded (?:on|in) this form", q)
    if quantity or present:
        obj = (quantity or present)[1]
        i, item = _read(rows, rf"{obj} inventory \(([0-9]{{1,7}}) units, (?:prepped|prepared)\) {_N} (?:lbs|kg)")
        if any(n != i and re.search(rf"\b{obj}\b.*[0-9]+ units", s) for n, s in rows):
            return
        value = int(item[1])
        if quantity:
            return _compare("inventory_count", i, value, quantity[2], _amount(quantity[3]), "units")
        return _fact(i, "inventory_quantity", f"prepared={value}")
    fuel = re.fullmatch(r"(?:the )?fuel load quantity is expressed in units of (weight|volume) "
                        r"rather than (weight|volume)", q)
    ratio = re.fullmatch(rf"(?:the )?fuel load accounts for ({_CMP}) half of the difference between "
                         r"(?:aircraft )?empty weight and maximum gross weight", q)
    if fuel or ratio:
        n, load = _read(rows, rf"fuel load(?: \(at departure\))?: ({_N}) (lbs|kg|gallons|liters|litres)")
        weight = load[2] in ("lbs", "kg")
        if fuel and fuel[1] != fuel[2]:
            return _fact(n, "fuel_dimension", f"unit={load[2]}", truth=weight == (fuel[1] == "weight"))
        if ratio and weight:
            i, empty = _read(rows, rf"(?:basic )?empty weight(?: \([a-z0-9-]+\))?: ({_N}) {load[2]}")
            j, maximum = _read(rows, rf"max(?:imum)? (?:allowable )?gross weight(?: \([a-z0-9-]+\))?: ({_N}) {load[2]}")
            space = _amount(maximum[1]) - _amount(empty[1])
            if 0 < _amount(load[1]) <= space:
                return _compare("half_weight_difference", f"{n},{i},{j}", _amount(load[1]),
                                ratio[1], space / 2, load[2])
    if re.fullmatch(r"(?:the )?(?:document|form) identifies the specific ([a-z]+) aircraft "
                    r"tail number or registration for this mission", q):
        agency = q.split("specific ")[1].split()[0]
        n, _ = _read(rows, re.escape(agency) + " aircraft operations center")
        j, code = _read(rows, r"flight id: (n[1-9][0-9]{0,4}[a-z]{0,2}) / [a-z -]+ date: .+")
        i, _ = _read(rows, rf"basic empty weight \({code[1]}\): {_N} (?:lbs|kg)")
        return _fact(n, "aircraft_reference", f"flight_line={j}", f"matching_weight_line={i}")


def _batch(q, rows):
    weights = re.fullmatch(r"(?:the )?composition section specifies component weights for every listed "
                           r"ingredient rather than giving only percentage ratios", q)
    mass = re.fullmatch(r"does the total weight of all individual ingredients listed equal the stated "
                        r"total quantity of (?:[a-z]+ )?mixture being prepared", q)
    binder = re.fullmatch(r"(?:the )?document identifies the binder type used in the mix"
                          r"(?: \(e\.g\., [^()]+\))?", q)
    if weights or mass or binder:
        a, section = _read(rows, r"(?:[a-z]+ )?composition ratios:")
        b, total = _read(rows, rf"total: ({_N}) (lbs|kg) 100(?:\.0+)?%")
        if a >= b or ("sand mixture" in q and "sand" not in section[0]):
            return
        amounts = {}
        for i, line in rows[a:b-1]:
            if not line or re.fullmatch(r"[- ]+|(?:temperature|grain fineness|grade): [a-z0-9 #-]+", line):
                continue
            m = re.fullmatch(r"([a-z -]+)(?: \([a-z -]+\))?: (" + _N + ") " + total[2] +
                             r" (" + _N + r")%(?: source: [a-z0-9 -]+)?", line)
            if not m or m[1] in amounts:
                return
            amounts[m[1]] = _amount(m[2]), _amount(m[3])
        if not amounts or sum(pct for _, pct in amounts.values()) != 100:
            return
        summed = sum(value for value, _ in amounts.values())
        if mass:
            n, charge = _read(rows, rf"batch quantity: ({_N}) {total[2]}(?: \(total mixed weight\))?")
            if _amount(charge[1]) == _amount(total[1]):
                return _compare("mass_balance", f"{a}..{b},{n}", summed, "exactly",
                                _amount(charge[1]), total[2])
        if weights:
            return _fact(a, "ingredient_weights", f"count={len(amounts)}", f"unit={total[2]}")
        if binder and any(re.fullmatch(r"[a-z-]+ binder", name) for name in amounts):
            return _fact(a, "named_binder", "typed binder ingredient")
    if re.fullmatch(r"has a specific grain fineness number or mesh size been documented for "
                    r"the base sand component", q):
        i, _ = _one(rows, r"^base sand(?: \([a-z ]+\))?: ")
        n, v = _read(rows, r"grain fineness: afs ([0-9]{1,4})(?:-([0-9]{1,4}))?")
        if i + 1 == n and 0 < int(v[1]) <= int(v[2] or v[1]):
            return _fact(n, "base_grain", f"field={v[0]}")
    if re.fullmatch(r"does the document report an afs grain fineness number(?: \([a-z -]+\))? for the batch", q):
        n, v = _read(rows, r"grain fineness number: ([0-9]{1,4})(?:-([0-9]{1,4}))? afs")
        i, measurement = _read(rows, r"gfn: ([0-9]{1,4})(?: ✓ pass)?")
        if int(v[1]) <= int(measurement[1]) <= int(v[2] or v[1]):
            return _fact(n, "batch_grain", f"line={i}", f"afs={measurement[1]}")
    if re.fullmatch(r"does the recipe specify a target moisture percentage(?: \(or moisture range\))? "
                    r"for the finished sand", q):
        n, _ = _read(rows, r"target physical properties:")
        i, v = _read(rows, rf"moisture content: ({_N})-({_N})%")
        if n < i <= n+6 and _amount(v[1]) <= _amount(v[2]) <= 100:
            return _fact(i, "moisture_band", f"target={v[1]}..{v[2]}%")
    if re.fullmatch(r"(?:the )?mixing sequence instructions list adding water (?:before|after) "
                    r"introducing the binder additive", q):
        n, _ = _read(rows, "mixing procedure:")
        i, _ = _read(rows, r"add water(?: [a-z0-9 ]+)?")
        j, _ = _read(rows, r"add (?:[a-z-]+ )?binder(?:, [a-z0-9 ]+)?")
        if n < min(i, j) and max(i, j) <= n+12:
            return _fact(n, "ingredient_order", f"water={i}", f"binder={j}", truth=(i < j) == ("before" in q))


def _readings(q, rows):
    fault = re.fullmatch(rf"(?:the )?voltage recorded at the time of a fault event (?:dropped |rose )?"
                         rf"({_CMP}) ({_Q}) volts", q)
    if fault:
        n, m = _read(rows, rf"voltage at time of fault: ({_N})v(?: \(spec: {_N}-{_N}v\))?")
        return _compare("fault_voltage", n, _amount(m[1]), fault[1], _amount(fault[2]), "V")
    voltage = re.fullmatch(rf"(?:the )?electrical supply to this system operates at ({_N}) volts or (higher|lower)", q)
    if voltage:
        n, m = _read(rows, rf"({_N})v supply to [a-z /]+")
        return _compare("supply_voltage", n, _amount(m[1]), "at least" if voltage[2] == "higher" else "at most",
                        _amount(voltage[1]), "V")
    pressure = re.fullmatch(r"does the document specify the pressure relief valve(?: \(prv\))? "
                            r"set pressure as a numeric value", q)
    temp = re.fullmatch(r"(?:the )?tag specifies the temperature rating/setting associated with the "
                        r"relief system(?: \([^()]+\))? in addition to pressure", q)
    if pressure or temp:
        n, _ = _read(rows, "pressure relief valve:")
        i, m = _read(rows, rf"set point: ({_N}) psi")
        if i == n+1:
            if pressure:
                return _fact(i, "set_pressure", f"psi={m[1]}")
            j, t = _read(rows, rf"relief temp: ({_N})°([fc])")
            if j == i+1:
                return _fact(j, "temperature_pressure", f"psi={m[1]}", f"temperature={t[1]}{t[2]}")
    if re.fullmatch(r"(?:the )?checklist records the inspection start time and end time in clock time"
                    r"(?: \(e\.g\., hh:mm\))?(?: for the site assessment)?", q):
        clock = r"((?:[01][0-9]|2[0-3]):[0-5][0-9])"
        n, _ = _read(rows, r"inspection date: [a-z0-9 ,/-]+")
        i, v = _read(rows, rf"time: {clock} [-–] {clock}")
        if i == n+1 and v[1] < v[2]:
            return _fact(i, "inspection_clock", f"start={v[1]}", f"end={v[2]}")
    if re.fullmatch(r"environmental conditions recorded during the inspection included temperature measurements", q):
        n, _ = _read(rows, r"inspection date: [a-z0-9 ,/-]+")
        i, v = _read(rows, r"weather conditions: [a-z -]+, (-?[0-9]{1,3}°[fc])")
        if n < i <= n+5:
            return _fact(i, "inspection_weather", f"temperature={v[1]}")


def _diagnostics(q, rows):
    duration = re.fullmatch(rf"(?:the )?diagnostic time(?: already invested)? ({_CMP}) ({_Q}) "
                            r"(hours?|minutes?)(?: of labor)?", q)
    if duration:
        n, v = _read(rows, rf"diagnostic time: ({_N}) (hrs?|hours?|minutes?|mins?)")
        minutes = _amount(v[1]) * (60 if v[2].startswith("h") else 1)
        threshold = _amount(duration[2]) * (60 if duration[3].startswith("h") else 1)
        return _compare("diagnostic_time", n, minutes, duration[1], threshold, "minutes")
    if re.fullmatch(r"battery (?:performance|load) test results include cold cranking amp "
                    r"\(cca\) measurements", q):
        i, m = _read(rows, r"battery (?:load|performance) test: ([0-9]{1,5}) cca"
                     r"(?: \(rated [0-9]{1,5} cca\))?(?: - (?:pass|marginal|fail))?")
        return _fact(i, "battery_test", f"cca={m[1]}")
    if re.fullmatch(r"physical connector inspections were performed and their condition is documented"
                    r" as good, corroded, loose, or otherwise described", q):
        i, _ = _read(rows, r"visual inspection of (?:harness and )?connectors?")
        n, obs = _read(rows, r"(?:[a-z]+ )?connector [a-z0-9-]+: (terminal corrosion|damage|wear)"
                       r" observed on pins? [0-9, ]+")
        return _fact(n, "connector_inspection", f"inspection={i}", f"observed={obs[1]}")
    any_status = re.fullmatch(
        r"at least one diagnostic trouble code has a [\"“](permanent|stored|pending|active)[\"”] "
        r"or [\"“](permanent|stored|pending|active)[\"”] status designation", q)
    any_active = re.fullmatch(
        r"were any of the retrieved trouble codes listed with a status equivalent to "
        r"[\"“]current/active[\"”] rather than only [\"“]history/stored[\"”]", q)
    all_active = re.fullmatch(
        r"all retrieved diagnostic trouble codes showed active status rather than stored or pending status", q)
    if any_active or any_status or all_active:
        desired = set(any_status.groups()) if any_status else {"active"}
        # A single supported example proves an existential, a counterexample
        # refutes a universal. No conclusion relies on an exhaustive code list.
        code = None
        for n, line in rows:
            if line.startswith("dtc "):
                code = n if re.match(r"dtc [a-z][a-z0-9]{4}(?:-[0-9]{2})? - ", line) else None
            elif code and n-code <= 3 and line.startswith("status: "):
                m = re.fullmatch(r"status: (active|permanent|stored|pending)(?: \((?:not currently active|"
                                 r"present during test|[0-9]+ occurrences? only on [0-9/]+)\))?", line)
                if (("not currently active" in line and m and m[1] == "active")
                        or ("present during test" in line and m and m[1] != "active")):
                    return
                if m and ((all_active and m[1] in ("pending", "stored")) or
                          (not all_active and m[1] in desired)):
                    return _fact(n, "trouble_status", f"code_line={code}", f"status={m[1]}",
                                 truth=not all_active)
                code = None


def resolve(q, rows):
    return (_tallies(q, rows) or _goods(q, rows) or _maintenance(q, rows) or _service(q, rows)
            or _inventory(q, rows) or _batch(q, rows) or _readings(q, rows) or _diagnostics(q, rows))
