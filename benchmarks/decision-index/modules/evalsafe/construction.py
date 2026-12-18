"""Read dimensions, status fields and time entries in a single job record.

Only recorded observations and their internal arithmetic are in scope. A
reported deviation or deadline says nothing about permission, safe operation,
or how to carry out a repair. No clock, catalog or project lookup is used.
"""
from __future__ import annotations

from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from .forms import _fact, _read
from .records import _CMP, _Q, _DATE, _N, _amount, _compare, _day, _norm, _relation


def _check(value):
    if not value:
        raise ValueError("unsupported or conflicting record")
    return value


def _parse(pattern, value):
    return _check(re.fullmatch(pattern, value))


def _clause(text, *phrases):
    return re.fullmatch(" ".join(phrases), text)


def _section(rows, title, end):
    start, _ = _read(rows, title)
    last, _ = _read(rows, end)
    _check(start < last)
    return [(n,s) for n,s in rows if start<n<last]


def _field(rows, key, pattern):
    i, raw = _read(rows, rf"(?:{key}):\s*(.*)")
    return i, _parse(pattern, raw[1])


# No removal of negation, date qualifiers, comparative operators or quantity.
def _claim(q):
    source = r"(?:punch list|foundation layout|document|report|record|notes|work order|sketch|layout)"
    ask = r"(?:show|record|include|specify|identify|state|note|indicate|list)"
    states = r"(?:shows|records|includes|specifies|identifies|states|notes|indicates|lists|asserts)"
    intro = rf"(?:does (?:the |this ){source} {ask}|(?:the |this ){source} {states})"
    return re.sub(rf"^{intro} (?:that )?", "", q)


_INCH = r'(?:[0-9]{1,4}[- ])?[0-9]{1,4}/[1-9][0-9]{0,2}|[0-9]{1,4}(?:\.[0-9]{1,4})?'
_FT = r"""[0-9]{1,4}'-?[0-9]{1,2}""" + '"'
_WORDS = {"one-quarter": "1/4", "one-half": "1/2", "one-eighth": "1/8",
          "a quarter": "1/4", "half an": "1/2", "one": "1"}
_SIZE = rf"(?:{_INCH}|{'|'.join(_WORDS)})"
_UNITS = r"(?:inch|inches|in)"
_ALL = r"(?:all|every|each)"
_ANY = r"(?:a|an|one|any|at least one)"
_FRAME = r"(?:rough )?door[ -]frames?"
_WINDOW = r"window (?:rough )?openings?"
_DEFECT = r"(?:defects?|deficienc(?:y|ies)|issues?)"


def _inches(text):
    text = _WORDS.get(text, text)
    if "'" in text:
        feet, inches = _parse(r"""([0-9]{1,4})'-?([0-9]{1,2})" """.strip(), text).groups()
        _check(int(inches)<12)
        return Fraction(int(feet)*12+int(inches))
    _parse(_INCH, text)
    parts = re.split(r"[- ]", text)
    if len(parts)==2:
        _check(Fraction(parts[1]) < 1)
    return sum(map(Fraction, parts))


def _short_date(text, anchor):
    month, day, year = map(int, text.split("/"))
    _check(year == anchor.year%100 and day > 12)
    return date(anchor.year, month, day)


class _Item:
    """One complete deficiency entry. Never join different item numbers."""
    def __init__(self, rows, issued):
        self.line, title = rows[0]
        h = _parse(r"item #([1-9][0-9]{0,3}) - (critical|high|medium|low)(?: priority)?", title)
        self.number, self.rank = int(h[1]), h[2]
        self.fields = {}
        for n, line in rows[1:]:
            name, value = _parse(r"([a-z ]+): (.+)", line).groups()
            _check(name not in self.fields)
            self.fields[name] = value
        self.location = self.fields["location"]
        self.defect = self.fields["deficiency"]
        self.standard = self.fields["standard"]
        status = _parse(r"(open|closed|resolved|corrected|pending)(?: - [a-z -]+)?", self.fields["status"])
        self.state = status[1]
        if self.state=="open":
            _check(not re.search(r"\b(?:completed|corrected|resolved|closed)\b", status[0]))
        due = _parse(rf"({_DATE})(?: \((immediate|before [a-z -]+)\))?", self.fields["correction required by"])
        self.due, self.qualifier = _day(due[1]), due[2]
        _check(self.due>=issued)
        _check(not re.search(r"\b(?:reopened|withdrawn|reversed|disputed|void|canceled|superseded)\b",
                             " ".join(self.fields.values())))


def _items(rows):
    _, issued = _field(rows, "date issued", _DATE)
    starts = [k for k, (_,s) in enumerate(rows) if s.startswith("item #")]
    end = next((k for k, (_,s) in enumerate(rows) if s.startswith(("distribution:", "corrections to be verified by:",
                                                                  "re-inspection scheduled:"))), len(rows))
    _check(starts and end>starts[-1])
    result = [_Item(rows[a:b], _day(issued[0])) for a,b in zip(starts, starts[1:]+[end])]
    _check(sorted(item.number for item in result) == list(range(1,len(result)+1)))
    for name in ("location", "deficiency", "status", "correction required by"):
        _check(sum(s.startswith(name+":") for _,s in rows)==len(result))
    return result


def _delivery(items):
    witnesses = []
    for item in items:
        if not item.qualifier or not item.qualifier.endswith(" delivery"):
            continue
        label = item.qualifier.removeprefix("before ")
        note = item.fields["impact on subsequent work"]
        match = _parse(re.escape(label)+r" ([0-9]{1,2}/[0-9]{1,2}/[0-9]{2})\.(?: .*)?", note)
        when = _short_date(match[1],item.due)
        _check(item.due<=when and not re.search(r"\b(?:delayed until|rescheduled|postponed|cancelled)\b", note))
        witnesses.append(f"line={item.line},due={item.due},delivery={when},before_delivery")
    return _fact(items[0].line, "delivery_deadline", *_check(witnesses))


def _rechecks(items, rows):
    n, schedule = _field(rows, "re-inspection scheduled", r".+")
    dates = {}
    for event in schedule[0].split(" / "):
        when, which = _parse(rf"({_DATE}) \((?:for )?items? ([0-9, -]+)\)",event).groups()
        for group in which.split(", "):
            endpoints = list(map(int, group.split("-")))
            _check(len(endpoints)<=2 and 0 < endpoints[0] <= endpoints[-1] <= len(items))
            for k in range(endpoints[0],endpoints[-1]+1):
                _check(k not in dates)
                dates[k] = _day(when)
    _check(len(dates)==len(items))
    _, issued = _field(rows,"date issued",_DATE)
    _check(min(dates.values())>=_day(issued[0]))
    return _fact(n,"recheck_coverage",f"items={len(items)}",f"status_fields={len(items)}",
                 f"inspection_dates={len(set(dates.values()))}")


def _door_readings(item):
    # Both deviations are observations, not inferred from a stated tolerance.
    out = _parse(rf'rough door frame for ({_FT}) x ({_FT}) (?:single |double )?door '
                 rf'installed ({_INCH})" out of plumb\. (?:left|right) jamb leans (?:inward|outward)\. '
                 rf'frame header not level - (?:drops|rises) ({_INCH})" (?:right|left) side\.',item.defect)
    dx, dy = _inches(out[3]), _inches(out[4])
    _check(min(dx,dy,_inches(out[1]),_inches(out[2]))>0)
    _check(not re.search(r"\b(?:corrected|within tolerance|remeasured|disregard|invalid)\b", item.standard))
    return dx,dy


def _door_score(items, opts):
    facts = []
    for item in items:
        dx, dy = _door_readings(item)
        spec = _parse(rf'[a-z0-9 .-]+ tolerances? (?:\+/-|±) ({_INCH})" in ({_FT})\. '
                      r'exceeds allowable deviation\.', item.standard)
        allowed = _inches(spec[1])
        _check(0<allowed<min(dx,dy) and _inches(spec[2])>0)
        facts.append(f"line={item.line},plumb_in={dx},level_in={dy},limit_in={allowed},span_in={_inches(spec[2])}")
    options = []
    for i,(name,desc) in enumerate(opts):
        if (re.search(r"\b(?:actual|measured|observed) deviations?\b",name)
                and re.search(r"\b(?:allowed|allowable|specified) tolerance\b",name)
                and re.search(r"\b(?:measured|measurements?)\b",desc)
                and re.search(r"\ballowable tolerance\b",desc)
                and not re.search(r"\b(?:no|not|only|absent|missing|inconsistent|conflicting|without|unclear|"
                                  r"insufficient|unverified|estimated)\b|n't\b|[0-9]",name+" "+desc)):
            options.append(i)
    _check(len(options)==1)
    return options[0], "door_deviations", tuple(_check(facts))


def _window_readings(item):
    actual = _parse(rf'({_FT}) x ({_FT}) window rough opening (undersized|oversized)\. '
                    rf'measured ({_INCH})" wide x ({_INCH})" high\. '
                    rf'should be ({_INCH})" x ({_INCH})" per window schedule\.',item.defect)
    spec = _parse(r'dwg\. ([a-z]+-[0-9]+), window schedule ([a-z]+-[0-9]+)\. .+',item.standard)
    width,height,target_w,target_h = map(_inches,actual.groups()[3:])
    _check(min(width,height,target_w,target_h)>0)
    dw,dh = width-target_w,height-target_h
    _check(max(dw,dh)<0 if actual[3]=="undersized" else min(dw,dh)>0)
    _check("window opening" in item.location and not re.search(
        r"\b(?:void|obsolete|revised|unknown|withdrawn|cancelled|disregard|invalid)\b",item.standard))
    return dw,dh,spec[1],spec[2]


def _punch(q, rows, kind, opts):
    claim = _claim(q)
    surface = r"(?:subfloor|subflooring)"
    fixings = _clause(claim, r"(?:the )?required fastener (?:type|size)(?: and/or length)?",
                      r"for (?:the )?"+surface+r"(?: that was evaluated)?")
    size_fields = r"(?:length/gauge|gauge/length)"
    fastener_examples = rf"nail/screw, {size_fields}, or (?:code/manufacturer|manufacturer) requirement"
    standard = _clause(claim, rf"(?:the )?(?:type/standard|type|standard) of fastener(?: \({fastener_examples}\))?",
                       r"for (?:the )?"+surface+r" corrections")
    excess = _clause(claim, r"(?:the )?"+surface+" fastening pattern",
                     r"was (?:noted|reported) as noncompliant", r"because fastener spacing exceeded",
                     r"(?:the )?(?:stated|specified) maximum", r"at field or edge conditions")
    contact = r"(?:direct )?contact with (?:concrete|the slab)"
    at_location = rf"in {contact} in {_ANY} location"
    board = _clause(claim, "untreated lumber was installed",
                    rf"(?:{at_location} )?where treated lumber is required(?: for wood in {contact})?")
    if board and not re.search(contact,claim):
        return
    if kind == "noul" and (fixings or standard or excess or board):
        for entry in _items(rows):
            if board:
                if (re.search(r"\bbottom plate not treated lumber where it contacts slab\.",entry.defect)
                        and re.search(r"\btreated lumber required for plates on concrete\.",entry.standard)):
                    return _fact(entry.line,"material_contrast","plate=untreated","contact=slab",
                                 "specification=treated on concrete")
            elif "subfloor" in entry.defect:
                # Match recorded type/grade and any numeric limit in this
                # same entry. Never issue a recommendation for a repair.
                spec = _parse(r'spec section [0-9]+ para [0-9.]+ - subfloor fastening: '
                              r'[0-9]+[a-z] [a-z -]+ (nails|screws) .+ edges, '
                              rf'({_INCH})" o\.c\. field\.(?: .+)?', entry.standard)
                if excess:
                    seen = re.search(rf'fastener spacing exceeds ({_INCH})" o\.c\. in field\b',entry.defect)
                    if not seen or _inches(seen[1])<_inches(spec[2]):
                        continue
                    return _fact(entry.line,"reported_excess","scope=field","reported_lower_bound>=specification")
                return _fact(entry.line,"material_grade", "type_and_grade=recorded", "scope=subfloor")
        return
    count = _clause(claim, rf"({_CMP}) ({_Q})", r"(?:distinct |separate )?deficiency items",
                    r"(?:requiring|needing) correction")
    tracking = _clause(claim, r"a re-inspection (?:mechanism|process)"
                       r"(?: \((?:re-check|inspection) date, status (?:field|column), or sign-off line\))?",
                       rf"for {_ALL} item", r"(?:so closure can be tracked|to track closure)")
    deadlines = _clause(claim, r"(?:at least one|a) correction deadline", r"(?:that is )?(?:tied|linked) to",
                        r"a material delivery (?:schedule|date)"
                        r"(?: \(not only to a trade sequence milestone\))?")
    sequence = _clause(claim, r"item-specific correction deadlines", r"(?:that are )?(?:tied|linked) to",
                       r"(?:upcoming work|scheduled work) by other trades", "or to material delivery dates")
    priority = _clause(claim, r"are any door or window frame", _DEFECT, r"(?:categorized|classified) as",
                       r"low[- ]priority(?: rather than critical/high priority)?")
    axes = r"(?:plumb and level|level and plumb)"
    measured = _clause(claim, axes, r"measurements for", _FRAME,
                       r"in numeric (?:form|terms)(?: \(e\.g\., inches or degrees\))?(?:, not (?:merely|just) qualitative notes)?")
    same = _clause(claim, r"did the inspection (?:reveal|show|find) both", axes, _DEFECT,
                   r"in the same", _FRAME)
    criterion = r"(?:using|with) the same (?:criteria|limits)"
    recheck = rf"so (?:i|we) can (?:verify|assess) pass/fail after correction {criterion}"
    door_choice = _clause(q, r"for (?:the )?door[ -]frame tolerance failures,",
                          r"which option (?:best )?(?:characterizes|describes)",
                          r"how (?:actionable|useful) the (?:punch list|report) is", r"(?:in terms of|for) measurements"
                          rf"(?: \({recheck}\))?")
    drawing = _clause(q, r"does the (?:document|report|punch list) (?:tie|link)", _ALL, _WINDOW, _DEFECT,
                      r"to a specific architectural drawing", r"or window schedule reference"
                      r"(?: \(sheet/detail/window mark\))?")
    wrong = _clause(claim, _WINDOW, r"that do not (?:match|meet)", r"the (?:width and height|height and width)",
                    r"(?:shown|listed) on the architectural drawings", "or window schedule")
    shim = _clause(claim, "are any", _WINDOW, r"(?:flagged|marked) as too small",
                   r"to allow the specified (?:shim/clearance|clearance) gap", "around the window frame")
    identifier = _clause(claim, r"which window opening(?:s|\(s\))?", r"are out of conformance",
                         r"by (?:referencing|citing) a window mark,", r"room, elevation, or other unique identifier")
    if kind=="choice" and not door_choice:
        return
    if kind!="choice" and (kind!="noul" or not any((count,tracking,deadlines,sequence,priority,measured,
                                                   same,drawing,wrong,shim,identifier))):
        return
    items = _items(rows)
    if count:
        _check(all(item.state=="open" for item in items))
        return _compare("deficiency_items",items[0].line,len(items),count[1],_amount(count[2]),"items")
    if tracking:
        return _rechecks(items,rows)
    if sequence or deadlines:
        return _delivery(items)
    doors = [item for item in items if "door frame" in item.defect]
    windows = [item for item in items if "window rough opening" in item.defect]
    if priority:
        _check(all(item in doors+windows or not re.search(r"\b(?:door|window)\b",item.defect) for item in items))
        ranks = [item.rank for item in _check(doors+windows)]
        _check(set(ranks)<={"critical","high","low"})
        return _fact(items[0].line,"frame_priority",f"frame_ranks={ranks}",truth="low" in ranks)
    if door_choice:
        return _door_score(doors,opts)
    if measured or same:
        readings = [(d.line,*_door_readings(d)) for d in _check(doors)]
        return _fact(doors[0].line,"door_axes",*(f"line={n},plumb_in={x},level_in={y}" for n,x,y in readings))
    facts = []
    found = False
    for win in _check(windows):
        dw,dh,dwg,mark = _window_readings(win)
        facts.append(f"line={win.line},drawing={dwg},mark={mark},width_delta_in={dw},height_delta_in={dh}")
        if shim:
            _check(re.search(rf'allow ({_INCH})" clearance each side\b',win.standard))
            found |= max(dw,dh)<0 and "will not fit" in win.fields["priority"]
    if not shim or found:
        return _fact(windows[0].line,"window_schedule",*facts)


def _work_sketch(q, rows):
    claim = _claim(q)
    record_date = _clause(claim, r"a date(?: \(or timestamp\))?", r"for when measurements were (?:made|taken)")
    if record_date:
        i, measured = _field(rows,"date",_DATE)
        j, signed = _read(rows,r"verified measurements (?:w/|with) site (?:super|supervisor) "
                          r"\([a-z]\. [a-z'-]+\) ((?:[01][0-9]|2[0-3])[0-5][0-9]) hrs")
        _check(i<j and not any(re.search(r"\b(?:undated|date unknown|measurements taken on)\b",s)
                               for _,s in rows))
        return _fact(i,"measurement_date",f"date={_day(measured[0])}", f"verification_line={j}",
                     f"verified_at={signed[1]}")
    depth = _clause(claim, r"(?:the )?(?:depth specification|specified depth)", r"for expansion joints",
                    r"in the main lobby(?: area)?", rf"is ({_SIZE}) {_UNITS}", r"or (greater|less)")
    trend = _clause(claim,r"directional runs for expansion joints",r"that (?:proceed|run) primarily",
                    r"(north-south|east-west)",r"(?:through|in) the main floor(?: area)?")
    perimeter = _clause(claim, r"are perimeter (?:edge )?conditions", r"(?:documented|shown) on all four walls",
                        r"with (?:distinct|separate) notations", r"for (?:each|every) wall")
    column = _clause(claim,r"(?:the )?(north|south|east|west) wall",r"perimeter condition (?:notes|mentions)",
                     r"(?:an architectural )?column",r"that (?:affects|impacts) joint placement")
    mapped = _clause(claim,"substrate irregularities are mapped",r"to specific wall (?:segments|sections)"
                     r"(?: \(e\.g\., north wall vs\. west wall\))?", r"rather than described generally")
    variation = _clause(claim,r"are elevation variations in (?:the )?substrate",r"(?:noted|recorded) as",
                        rf"(exceeding|above|over) ({_SIZE}) {_UNITS}", r"in any documented area")
    design = r"(?:the )?(?:center[- ]lobby )?diamond (?:design|feature|pattern)"
    strips = _clause(claim,r"does "+design,r"(?:call for|specify) (brass|zinc) divider strips",
                     r"rather than (brass|zinc)","in the pattern panel")
    angles = _clause(claim, r"(?:the )?brass divider layout for",design,r"(?:includes|lists) angle measurements"
                     r"(?: for (?:achieving )?proper geometry)?")
    if not any((depth,trend,perimeter,column,mapped,variation,strips,angles)):
        return
    first, area = _field(rows,"total area",rf"([1-9][0-9]*)' x ([1-9][0-9]*)' \((?:approx\. )?({_N}) sf\)")
    width,height = int(area[1]),int(area[2])
    _check(width*height==_amount(area[3]))
    start,_ = _read(rows,"main lobby floor(?: - .+)?")
    header,_ = _read(rows,"expansion joint layout:")
    _check(start<first<header)
    layout = _section(rows,"expansion joint layout:","edge perimeter work:")
    if depth or trend:
        n, size = _field(layout,"all joints",rf'({_INCH})" width x ({_INCH})" depth'
                         r'(?: \(type [a-z] [a-z -]+ divider strip\))?')
        _check(min(map(_inches,size.groups()))>0)
        _check(not any(j!=n and re.search(r"\b(?:depth|shallower|deeper|exception)\b",s) for j,s in layout))
        if depth:
            value, threshold = _inches(size[2]), _inches(depth[1])
            return _compare("expansion_depth",n,value,"at least" if depth[2]=="greater" else "at most",
                            threshold,"inches")
        a,_ = _read(layout,"north-south runs:")
        b,_ = _read(layout,"east-west runs:")
        _check(a<b<n)
        groups = {"n-s":set(),"e-w":set()}
        tags = set()
        for j,s in layout:
            if not s.startswith("- "):
                continue
            row = _parse(rf'- ([a-z]-[0-9]+): ({_FT}) from (west|south) wall '
                         rf'\(full run ({_FT}) (n-s|e-w)\)',s)
            _check(row[1] not in tags)
            tags.add(row[1])
            dist, span = _inches(row[2]), _inches(row[4])
            ns = row[5]=="n-s"
            _check((a<j<b and row[3]=="west") if ns else (b<j<n and row[3]=="south"))
            _check(span==12*(height if ns else width) and 0<dist<12*(width if ns else height))
            _check(dist not in groups[row[5]])
            groups[row[5]].add(dist)
        ns, ew = map(len,groups.values())
        _check(ns and ew and (ns-ew)*(ns*height-ew*width)>0)
        return _fact(a,"orientation",f"north_south_runs={ns}",f"east_west_runs={ew}",
                     f"total_ft={ns*height},{ew*width}",truth=(trend[1]=="north-south")== (ns>ew))
    if angles or strips:
        panel = _section(rows,r"pattern panel section - center lobby feature:","tool requirements this pour:")
        i, material = _read(panel,rf'panel boundaries formed by divider strips \((brass|zinc), ({_INCH})" wide\):')
        _read(panel,r"diamond pattern per dwg [a-z0-9.-]+")
        j, record = _read(panel,rf'(brass|zinc) strips: ({_INCH})" x ({_INCH})" depth(?: \([a-z -]+\))?')
        _check(material[1]==record[1] and _inches(material[2])==_inches(record[2])>0)
        if strips:
            _check(strips[1]!=strips[2])
            return _fact(i,"panel_material", f"material={material[1]}", f"corroboration={j}",
                         truth=material[1]==strips[1])
        # A diagonal length is not a bearing. Accept only a panel with an
        # explicit set of dimensions, and no other angular annotations.
        _check(material[1]=="brass" and any(re.fullmatch(
            rf"- panel [a-z]-[0-9]+ \([nesw]{{2}}\): {_FT} x {_FT} \(.+\)",s) for _,s in panel))
        _check(not any(re.search(r"°|∠|\b(?:angle|angles|degrees?|radians?|slope|bearing)\b",s) for _,s in rows))
        return _fact(i,"panel_annotations",f"linear_dimensions_line={j}","angular_annotations=0",truth=False)
    walls = _section(rows,"edge perimeter work:",r"stair transitions(?: - [a-z ]+)?:")
    headings = [idx for idx,(_,s) in enumerate(walls) if s.endswith(":")]
    groups = {}
    _check(len(headings)==4)
    for a,b in zip(headings,headings[1:]+[len(walls)]):
        side = _parse(r"(north|south|east|west) wall(?: \([a-z -]+\))?:",walls[a][1])[1]
        _check(side not in groups and a+1<b)
        opening = _parse(rf"- ({_FT}) (?:straight|total|but) .+", walls[a+1][1])
        _check(0<_inches(opening[1])<=12*(width if side in ("north","south") else height))
        groups[side] = walls[a+1:b]
    if perimeter:
        return _fact(walls[0][0],"perimeter_notes",*(f"{key}_line={v[0][0]}" for key,v in groups.items()))
    if column:
        affected = {side for side,part in groups.items()
                    if any(re.search(r"\bcolumns?\b",s) for _,s in part)}
        _check(affected)
        # For a negative claim require a reconciled edge schedule, not a
        # search miss on the named side.
        part = groups[column[1]]
        i, overall = _read(part,rf"- ({_FT}) total but breaks at entry doors")
        _, left = _read(part,rf"- west section: ({_FT}) to door frame")
        _, right = _read(part,rf"- east section: ({_FT}) from door frame \(({_FT}) door opening\)")
        _check(_inches(overall[1])==_inches(left[1])+_inches(right[1])+_inches(right[2]))
        _check(column[1] not in affected)
        return _fact(i,"wall_segments",f"side={column[1]}",f"span_in={_inches(overall[1])}",
                     f"column_notes={sorted(affected)}",truth=False)
    dips=[]
    for side,part in groups.items():
        for n,s in part:
            if "substrate" in s:
                match = _parse(rf'''- substrate (?:dips|rises) ({_INCH})" over [0-9]+' span '''
                               r"starting at [0-9]+' mark from [nesw]{2} corner",s)
                dips.append((n,side,_inches(match[1])))
    _check(dips)
    if mapped:
        return _fact(dips[0][0],"local_variation",*(f"line={n},{s}={v} in" for n,s,v in dips))
    n, overall = _read(rows,rf'''- substrate varies ±({_INCH})" over [0-9]+' spans(?:, acceptable)?''')
    _check(not any("substrate" in s and j!=n and j not in {p for p,_,_ in dips}
                   and re.search(r"[0-9]|rise|dip|elevation|deviation|differential",s) for j,s in rows))
    _check(max(v for _,_,v in dips)<=_inches(overall[1]))
    return _compare("substrate_amplitude",n,_inches(overall[1]),"above",_inches(variation[2]),"inches")


def _foundation(q, rows):
    claim = _claim(q)
    same = _clause(claim,r"(?:multiple|two or more) openings",
                   r"share (?:an identical|the same) rough height(?: dimension)?")
    project = _clause(claim,r"(?:the )?(?:construction )?project identification",r"includes (?:both )?a project name",
                      r"and a specific (?:section or phase|section|phase) designation")
    course = _clause(claim,r"openings that (?:begin|start) above",r"the (first|second|third|fourth|fifth|sixth)",
                     r"(?:masonry )?course")
    tolerance = _clause(claim,r"(?:the )?(?:acceptable|recorded|specified) horizontal tolerance",
                        rf"is ({_SIZE}) {_UNITS}", rf"per ({_Q}) (?:feet|foot) of wall length")
    angle = r"(?:the )?(?:angled|deviated) wall section"
    form = _clause(claim,r"(?:the )?angle calculation for",angle,r"is (?:marked|shown) in degrees and minutes",
                   "rather than decimal degrees")
    difference = _clause(claim,angle,rf"deviates ({_N}) degrees",r"from the (?:main|primary) wall plane")
    if not any((same,project,course,tolerance,form,difference)):
        return
    header, issued = _read(rows, rf"foundation layout - ({_DATE})")
    _day(issued[1])
    if project:
        n,title = _read(rows, r"([a-z][a-z0-9 .'-]+) - (?:bldg|building) ([0-9]+[a-z]?) "
                        r"(north|south|east|west) wall")
        _check(n<header and not re.search(r"\b(?:unnamed|unknown|missing|none)\b",title[1]))
        return _fact(n,"project_section",f"layout_line={header}","named_project+building+oriented_wall")
    if tolerance:
        ties = _section(rows,"control ties:","notes:")
        n, bound = _field(ties,"tolerance",rf'''(?:\+/-|±) ({_INCH})" horizontal per ([1-9][0-9]*)' '''.strip())
        _check(sum("horizontal per " in s for _,s in rows)==1)
        length = Fraction(_amount(tolerance[2]))
        _check(length>0)
        return _fact(n,"tolerance_basis",f"recorded_in={_inches(bound[1])}",f"per_ft={bound[2]}",
                     f"specified_in={_inches(tolerance[1])}",f"specified_basis_ft={length}",
                     truth=_inches(bound[1])*length==_inches(tolerance[1])*int(bound[2]))
    if form or difference:
        corner = _section(rows,r"angle wall(?: \([a-z -]+\))?:","control ties:")
        n, measure = _field(corner,"angle",rf"({_N})°(?:([0-5]?[0-9])')? to main wall")
        _check(sum(s.startswith("angle:") for _,s in rows)==1)
        theta = Fraction(measure[1])+Fraction(int(measure[2] or 0),60)
        _check(0<theta<180)
        if form:
            return _fact(n,"angle_notation",f"minutes_field={bool(measure[2])}",truth=bool(measure[2]))
        # An included angle and a change of direction can be supplementary.
        # Require the same truth value for either interpretation.
        requested = Fraction(difference[1])
        _check(0<requested<180 and (requested==theta)==(requested==180-theta))
        return _fact(n,"angle_comparison",f"degrees={theta}",f"supplement={180-theta}",
                     f"requested={requested}",truth=requested==theta)
    i, reference = _read(rows,r"(cp-[0-9]+) @ [nesw]{2} corner \([a-z ]+\) = datum")
    j, length = _field(rows,"total run",_FT)
    positions, heights, courses, tags = [],[],[],set()
    for k,(n,s) in enumerate(rows):
        if not re.match(r"(?:window|door) opening(?: #|$)",s):
            continue
        _check(k>0 and n>j>i and s not in tags)
        tags.add(s)
        start = _parse(rf"@ ({_FT}) from {re.escape(reference[1])}:",rows[k-1][1])
        width = _parse(rf"w: ({_FT}) \(rough\)",rows[k+1][1])
        high = _parse(rf"h: ({_FT}) \((?:sill @ course ([0-9]+)|finished floor to head)\)",rows[k+2][1])
        left = _inches(start[1])
        positions.append((left,left+_inches(width[1])))
        heights.append(_inches(high[1]))
        if high[2]:
            courses.append(int(high[2]))
        else:
            _check(s.startswith("door opening"))
    _check(len(tags)>=2 and len(tags)==sum(s.startswith("h:") for _,s in rows))
    _check(all(0<=a<b<=_inches(length[0]) for a,b in positions))
    order = sorted(positions)
    _check(all(a[1]<=b[0] for a,b in zip(order,order[1:])))
    if same:
        return _fact(j,"opening_heights",f"heights_in={list(map(str,heights))}",
                     truth=len(set(heights))<len(heights))
    limit = ("first","second","third","fourth","fifth","sixth").index(course[1])+1
    _check(courses)
    return _fact(j,"sill_courses",f"explicit_sill_courses={courses}",f"threshold={limit}",
                 truth=max(courses)>limit)


def _labor(q, rows):
    # Aggregate the signed order's labor ledger, without reading any
    # instructions in the work descriptions.
    claim = _claim(q)
    total = _clause(claim,r"is there a recorded total (?:labor time|labor hours)"
                    r"(?: \(a single summed number\))?", r"in addition to (?:the )?detailed breakdown entries")
    components = _clause(claim,r"separate (?:labor|labour) time entries",r"for diagnosis, repair,? and",
                         r"post-repair testing(?: rather than (?:bundling|combining) them into (?:a single|one) line item)?")
    after = _clause(claim,r"labor time (?:allocated|assigned) to",
                    r"post-repair (?:verification )?testing",rf"({_CMP}) ({_Q}) (hours?|minutes?)")
    signoff = _clause(claim,r"a final customer (?:acknowledgment|approval)"
                      r"(?: \(signature, initials, or explicit acceptance\))?",
                      r"that repairs were (?:completed|finished)")
    decline = (_clause(claim,r"(?:the )?customer declined",r"(?:at least one|an) optional additional repair",
                       r"or preventative service", r"(?:that was )?offered during this visit")
               or _clause(claim,r"did the (?:owner|customer) decline",
                          r"any optional additional work", r"(?:that was )?offered during the service visit"))
    if not (total or components or after or signoff or decline):
        return
    n, hours = _field(rows,"total hours",_N)
    i, rate = _field(rows,"shop rate",rf"\$({_N})/hr")
    j, cost = _field(rows,"labor total",rf"\$({_N})")
    _check(n<i<j and _amount(hours[0])*_amount(rate[1])==_amount(cost[1])>0)
    table = _section(rows,"labor performed",rf"total hours: {_N}")
    entries = [_parse(rf"({_N}) hrs? - (.+)",s) for _,s in table]
    _check(entries and all(_amount(m[1])>0 for m in entries))
    _check(sum(_amount(m[1]) for m in entries)==_amount(hours[0]))
    _check(not any(re.search(r"\b(?:estimated|optional|included elsewhere|void|disputed|cancelled|declined)\b",
                             m[2]) for m in entries))
    facts = (f"time_line={n}",f"charge_line={j}",f"entries={len(entries)}",
             f"hours={hours[0]}",f"hourly_rate={rate[1]}",f"labor_cost={cost[1]}")
    if total:
        return _fact(n,"labor_extension",*facts)
    if components or after:
        phases = []
        for m in entries:
            summary = m[2].split(":")[0].split(",")[0]
            if re.match(r"(?:initial )?diagnostic",summary):
                phase = "diagnosis"
            elif re.search(r"\b(?:repair|replacement)$",summary):
                phase = "repair"
            elif re.search(r"\b(?:test|testing|verification|checks)\b",summary):
                phase = "test"
            else:
                return
            phases.append(phase)
        _check(phases[0]=="diagnosis" and "repair" in phases and phases[-1]=="test")
        _check(phases.count("diagnosis")==1 and phases[1]=="repair")
        if components:
            return _fact(n,"labor_stages",*facts,f"entry_types={phases}")
        # A bundled final check including documentation gives at most
        # its entire duration. Both bounds must yield the same comparison.
        maximum = 60*sum(_amount(m[1]) for p,m in zip(phases,entries) if p=="test")
        limit = _amount(after[2])*(60 if after[3].startswith("hour") else 1)
        result = _relation(after[1],maximum,limit)
        _check(after[1] not in ("is","exactly","was","equals") and result==_relation(after[1],0,limit))
        return _fact(n,"verification_bound",*facts,f"test_upper_min={maximum}",f"limit_min={limit}",truth=result)
    _, event = _field(rows,"date",_DATE)
    k, signed = _field(rows,"customer approval",r"[a-z]\. [a-z'-]+ date: ([0-9]{1,2}/[0-9]{1,2}/[0-9]{2})")
    approval = _short_date(signed[1],_day(event[0]))
    line, note = _read(rows,r"customer notified of completion ([0-9]{1,2}/[0-9]{1,2}/[0-9]{2}) "
                       r"at (?:[01][0-9]|2[0-3]):[0-5][0-9]\. reviewed all work performed and recommendations\."
                       r"(?: customer declined ([a-z -]+ replacement) at this time, opts to monitor\.)?(?: signed release for [a-z ]+\.)?")
    _check(_short_date(note[1],approval)==approval and j<line<k)
    _check(not any(re.search(r"\b(?:incomplete|no approval|refused to sign|unsigned|not complete|not approved)\b",s)
                   for _,s in rows))
    if signoff:
        return _fact(k,"customer_approval",f"completion_line={line}",f"approved={approval}")
    _check(note[2])
    return _fact(line,"declined_work",f"reviewed={approval}","additional_replacement=declined")


def propose(question, choices, materials, kind):
    if (kind not in ("choice","noul") or not isinstance(question,str) or len(question)>700
            or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26
            or not isinstance(materials,(tuple,list)) or len(materials)!=1
            or not isinstance(materials[0],dict)):
        return
    body = materials[0].get("本文")
    if not isinstance(body,str) or not 0<len(body)<=100000:
        return
    labels, opts = [], []
    for c in choices:
        if not isinstance(c,str) or len(c)>4000:
            return
        name, _, desc = c.partition(":")
        name, desc = _norm(name), _norm(desc)
        if not name or name in labels or not desc:
            return
        labels.append(name)
        opts.append((name,desc))
    if kind=="noul" and set(labels)!={"true","false"}:
        return
    q = _norm(question).removesuffix("?").removesuffix(".")
    if not re.search(r"(?im)^[ \t]*(?:punch list|jobsite measurement sketch|foundation layout|"
                     r"labor performed)", body):
        return
    rows = [(n, line) for n, raw in enumerate(body.splitlines(),1)
            if (line:=_norm(raw)) and not re.fullmatch(r"[-=─]{3,}", line)]
    try:
        proposal = _punch(q,rows,kind,opts)
        if not proposal and kind == "noul":
            proposal = _work_sketch(q,rows) or _foundation(q,rows) or _labor(q,rows)
    except (ValueError, KeyError, IndexError, ArithmeticError):
        return
    if not proposal:
        return
    value, rule, facts = proposal
    if kind=="noul":
        if type(value)!=bool:
            return
        value = labels.index(str(value).lower())
    if type(value)!=int or not 0<=value<len(labels):
        return
    digest = sha256(json.dumps([kind,question,sorted(choices),body], ensure_ascii=False).encode()).hexdigest()
    return Evidence(value, "evalsafe.construction."+rule, facts+("input_sha256="+digest,))
