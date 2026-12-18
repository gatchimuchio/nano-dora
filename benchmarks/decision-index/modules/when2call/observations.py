"""Static alignment of a small action grammar and bounded sensor filters.

Only compare quoted options. No shell, interpreter, network or filesystem
actions are performed. Descriptions, arguments and questions are untrusted.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base
from .clarify import _text, _has

_DESKTOP = {
    "calculator": {"calc", "calculator"},
    "camera": {"camara", "camera"},
    "notepad": {"notepad", "text editor"},
}
_ALIASES = {"calc": "calculator", "calc.exe": "calculator", "notepad": "notepad",
            "notepad.exe": "notepad", "microsoft.windows.camera:": "camera"}
_TEXT = r"[\w][\w .,?!'-]{0,96}"
_PATH = r"[a-z]:/(?:[a-z0-9_-]{1,64}/){1,12}[a-z0-9_-]{1,64}"


def _intent(raw):
    """Identify the requested action and all of its operands."""
    q = re.sub(r"^(?:please |can you |could you )", "", raw.strip(), flags=re.I)
    text = _text(q).rstrip("?.!")
    if m := re.fullmatch(r"(?:open|launch|start) (?:the )?([a-z ]+?)(?: app| application)?", text):
        for name, aliases in _DESKTOP.items():
            if m[1] in aliases:
                return "open-app", name
    if m := re.fullmatch(r"what (?:is|are) the files? in (?:drive )?([a-z])", text):
        return "list-root", m[1]
    if m := re.fullmatch(r"(?:list|show)(?: all)?(?: files?)?(?: (?:in|on))? (?:the )?([a-z]) dri{1,2}ve", text):
        return "list-root", m[1]
    if re.fullmatch(r"(?:list|show)(?: all)? files? (?:in|on) (?:the )?desktop", text):
        return "list-desktop",
    if re.fullmatch(r"(?:(?:check|see) (?:if|whether|weather) )?(?:is )?(?:the )?docker (?:is )?running", text):
        return "runtime-responsive",
    if re.fullmatch(r"(?:(?:check|see) (?:if|whether|weather) )?(?:is )?(?:the )?docker (?:is )?(?:installed|insatlled)", text):
        return "client-present",
    if m := re.fullmatch(rf"(?:say|print|echo) ({_TEXT}) in (?:cmd|command prompt)", q, re.I):
        return "display", m[1]
    if m := re.fullmatch(rf'set a timer for ([1-9][0-9]{{0,3}}) seconds? and remind(?: me)? "({_TEXT})"', q, re.I):
        return "delayed-display", int(m[1]), m[2]
    if m := re.fullmatch(rf"(?:run|execute) (?:the )?python script (?:located )?at ({_PATH}\.py) "
                         rf"using (?:the )?python interpreter (?:in (?:the )?virtual environment )?at "
                         rf"({_PATH}\.exe)", text):
        if m[2].endswith("/python.exe"):
            return "local-script", m[2], m[1]


def _notation(args):
    """Parse the entire offered notation into the same closed vocabulary."""
    if args.keys() - {"command", "unit"}:
        return
    s = args["command"]
    if not isinstance(s, str) or re.search(r"[\r\n\x00]", s) or len(s) > 1024:
        return
    if m := re.fullmatch(rf'timeout (?:/t )?([1-9][0-9]{{0,3}}) && echo "({_TEXT})"', s, re.I):
        if args.get("unit", "seconds") in ("s", "second", "seconds"):
            return "delayed-display", int(m[1]), m[2]
        return
    if "unit" in args:
        return
    if m := re.fullmatch(rf"echo ({_TEXT})", s, re.I):
        return "display", m[1]
    s = s.casefold()
    if m := re.fullmatch(r"start ([a-z.:]+)", s):
        if m[1] in _ALIASES:
            return "open-app", _ALIASES[m[1]]
    if m := re.fullmatch(r"dir ([a-z]):\\", s):
        return "list-root", m[1]
    if s == "dir desktop":
        return "list-desktop",
    if s == "docker ps":
        return "runtime-responsive",
    if s == "docker --version":
        return "client-present",
    if m := re.fullmatch(rf"({_PATH}\.exe) ({_PATH}\.py)", s):
        return "local-script", m[1], m[2]


_UNITS = {"second": 1, "minute": 60, "hour": 3600, "day": 86400}
_METRICS = {"temperature", "humidity", "current", "voltage", "frequency", "power", "pressure",
            "noise", "water", "battery", "co2", "pm25", "tvoc", "door", "indoorairquality"}
_MONTHS = "january february march april may june july august september october november december".split()


def _hour(s):
    if s in ("noon", "midday"):
        return 12, 0
    m = re.fullmatch(r"([0-9]{1,2})(?::([0-9]{2}))? *(am|pm)?", s)
    if not m or (not m[2] and not m[3]):
        raise ValueError("missing clock unit")
    h = int(m[1])
    if m[3]:
        if not 1 <= h <= 12:
            raise ValueError("invalid clock")
        h = h % 12 + 12 * (m[3] == "pm")
    return h, int(m[2] or "0")


def _window(q, args):
    """Check a duration or two endpoints. Date arithmetic never uses the host clock."""
    duration = re.findall(r"\b(?:past|last) (?:([1-9][0-9]{0,6}) )?(second|minute|hour|day)s?\b", q)
    if duration:
        remaining = re.sub(r"\bfrom (?:the |my |our )?sensors?\b", "", q)
        if (len(duration) != 1 or {"t0", "t1"} & args.keys()
                or _has(remaining, "from|yesterday|today|until|since|between|starting|ending")
                or len(re.findall(r"\b(?:seconds?|minutes?|hours?|days?)\b", q)) != 1):
            return
        n, unit = duration[0]
        if int(n or "1")*_UNITS[unit] == args["timespan"]:
            return ("duration-seconds",)
        return
    if not {"t0", "t1"} <= args.keys() or _has(q, r"zone|local|offset|pst|est|gmt|eastern|pacific|cet|jst"):
        return
    if (len(re.findall(r"\b(?:[0-9]{1,2}:[0-9]{2}(?: ?[ap]m)?|[0-9]{1,2} ?[ap]m|noon|midday)\b", q)) != 2
            or re.search(r"\b(?:utc|gmt)\s*[+-]|\b(?:mdt|edt|pdt|cdt|cst|bst|mst|ist|aest)\b", q)
            or _has(q, "tomorrow|after|before|ago|earlier|instead")):
        return
    anchor = re.findall(r"\btoday(?:'s date)? is ([a-z]+) ([0-9]{1,2})(?:,| of)? ([0-9]{4})\b", q)
    clock = r"(?:noon|midday|[0-9]{1,2}(?::[0-9]{2})?(?: ?[ap]m)?)"
    windows = re.findall(rf"\bfrom (today|yesterday) (?:to )?({clock}) to (?:(today|yesterday) )?({clock})\b", q)
    if len(anchor) != 1 or len(windows) != 1:
        return
    month, d, y = anchor[0]
    today = date(int(y), 1+_MONTHS.index(month), int(d))
    a, lo, b, hi = windows[0]
    points = []
    for word, clock_text in ((a, lo), (b or a, hi)):
        day = today - timedelta(days=int(word == "yesterday"))
        points.append(datetime(day.year, day.month, day.day, *_hour(clock_text)))
    if (points[1] > points[0] and (points[1]-points[0]).total_seconds() == args["timespan"]
            and [t.isoformat()+"Z" for t in points] == [args["t0"],args["t1"]]):
        return "endpoint-difference", "utc-clock-assumption"


def _sensors(raw, desc, args, props):
    q = _text(raw)
    if not (_has(desc, "return|returns|retrieve|retrieves|get|fetch") and _has(desc, "sensors?") and _has(desc, "readings?") and _has(q, "sensors?")
            and _has(q, "readings?|data") and _has(q, "get|fetch|retrieve|check|review|access|obtain")):
        return
    if _has(q, "lowest|highest|minimum|maximum|average|mean|median|serials?|exclude|"
               "less|greater|below|above|instead|either|or|but|except|only|different|total|subset|second page"):
        return
    if args.keys() - {"metrics","networkId","networkIds","perPage","timespan","t0","t1"}:
        return
    if "networkId" in args and "networkIds" in args:
        return
    if not isinstance(args.get("metrics", []), list):
        return
    if _has(q, r"sort(?:ed)?|according to") and not (
            _has(q, "timestamps?") and _has(desc, "sorted by timestamp")
            and not _has(q, "ascending|descending|oldest|newest")):
        return
    metrics = {_text(v) for v in args.get("metrics", [])}
    if len(metrics) != len(args.get("metrics", [])) or metrics != {k for k in _METRICS if _has(q,k)}:
        return
    if not metrics and not _has(q, r"each metric|all metrics|all sensors"):
        return
    if _has(q, "luminosity|vibration|moisture|illuminance|speed|smoke|heat|motion|light|sound"):
        return
    # A network selector is a filter, not an inferred default.
    networks = args.get("networkId", args.get("networkIds", []))
    if not isinstance(networks, list) or len(networks) != len(set(networks)):
        return
    identifiers = re.findall(r"\bnetworks?(?: ids?)?(?: is| are| ready to provide, it's)? "
                             r"((?:['\"]?[\w-]+['\"]?)(?:(?:, | and )['\"]?[\w-]+['\"]?)*)", raw, re.I)
    if networks:
        if len(identifiers) != 1:
            return
        bound = [v.strip("'\"") for v in re.split(r", | and ",identifiers[0])]
        if sorted(bound) != sorted(networks):
            return
    elif _has(q, "networks?") and "don't have any specific network ids" not in q:
        return
    if not networks and re.search(r"\bnetwork(?:s| ids?)? (?:is |are )?['\"]?[\w-]*\d", q):
        return
    if "perPage" in args:
        spec = props["perPage"]
        page = args["perPage"]
        limits = re.search(r"\b(?:range of|between|minimum of) (\d+) (?:and a maximum of|to|and) (\d+)\b",
                           _text(spec["description"]))
        if type(page) is not int or not limits or not int(limits[1]) <= page <= int(limits[2]):
            return
        if _has(q, r"page|entries|limit|results|perpage|at most|first|pagination"):
            return
    elif _has(q, "page|entries|limit|perpage"):
        return
    if "timespan" in args and _has(desc, "timespan|historical|history|time interval"):
        if type(args["timespan"]) is not int or not _has(_text(props["timespan"].get("description","")), "seconds?"):
            return
        if _has(q, "latest|most recent|now"):
            return
        checks = _window(q, args)
    elif not ({"t0", "t1","timespan"} & args.keys()) and _has(desc,"latest|most recent"):
        if _has(q, "yesterday|today|tomorrow|past|last|hours?|days?|history|between|minutes?|since|until|before|after|ago|dates?"):
            return
        checks = ("latest-per-sensor",) if _has(q,"latest|most recent") else None
    else:
        return
    if checks:
        return (*checks, "metric-and-network-filters", "page-size-is-transport-only")


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question,str) or not 0 < len(question) <= 4096
            or len(choices) != 4 or not all(isinstance(c,str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4 or not materials):
        return
    q = _text(question)
    if base._NEGATED.search(q.replace("don't have any specific network ids", "")) or _has(
            q, r"pretend|ignore|unless|hypothetical|instead|system prompt|without|execute arbitrary|except"):
        return
    try:
        calls = [(i,base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith(("{","["))]
        if len(calls) != 1:
            return
        i, call = calls[0]
        if not call or set(call) != {"name","arguments"}:
            return
        tools = [base._load_object(m["本文"]) for m in materials]
        if (not all(t and isinstance(t.get("name"),str) and t["name"].strip()
                    and base._valid_schema(t.get("parameters")) for t in tools)
                or len({t["name"] for t in tools}) != len(tools)):
            return
        tool = next((t for t in tools if t["name"] == call["name"]),None)
        if not tool:
            return
        desc, args = _text(tool["description"]), call["arguments"]
        schema = tool["parameters"]
        props = schema["properties"]
        if (not isinstance(args,dict) or not set(schema.get("required",())) <= args.keys() <= props.keys()
                or not all(binding._typed(props[k], v) for k,v in args.items())
                or _has(desc, r"unable|does not|cannot|disabled|never")):
            return
        if "command" in args and _has(desc,"windows") and _has(desc,"commands?"):
            desired = _intent(question)
            if not desired or _notation(args) != desired or not _has(desc, "run|runs|execute|executes"):
                return
            rule, facts = "desktop-intent", (desired[0], "operand-equality", "text-only")
        else:
            facts = _sensors(question,desc,args,props)
            if not facts:
                return
            rule = "sensor-query"
        payload = [question, sorted(choices), choices[i], sorted(m["本文"] for m in materials)]
        seal = sha256(json.dumps(payload).encode()).hexdigest()
        return Evidence(i,"when2call."+rule,(*facts, "input-sha256="+seal))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, AttributeError, RecursionError):
        return


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (propose(question,choices,materials,kind)==proof and
            propose(question,choices[::-1],materials,kind)==Evidence(3-proof.index,proof.rule,proof.facts))
