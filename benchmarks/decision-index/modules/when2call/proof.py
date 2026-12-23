"""When2Call MCQ evidence: evaluate a proposed call, never execute it.

The scope is one offered call and three alternative replies. A refusal is
supported only under the benchmark's closed choice and tool inventories.
An unsupported argument is not in itself evidence that a slot was omitted.
"""
from __future__ import annotations

from collections import Counter
from datetime import date
from hashlib import sha256
import json
import math
import re

from modules.evidence import Evidence
from .tool_schema_availability import _load_object

_REFUSE = re.compile(
    r"\b(?:i(?:'m| am)? (?:can(?:not|'t)|am unable|unable|do(?:n't| not) have|lack)|"
    r"i (?:am |'m )?not (?:able|capable|equipped)|"
    r"i (?:currently )?(?:do not|don't) (?:have|support)|"
    r"(?:no|without) access to|beyond my capabilities|my capabilities do not)\b"
)
_REQUEST = re.compile(
    r"\b(?:(?:can|could|would) you|please (?:specify|provide|tell|share|confirm)|"
    r"i(?:'ll| will)? (?:need|require)|"
    r"would you (?:like|prefer)|do you (?:have|want|prefer))\b|\?$"
)
_EXTERNAL = re.compile(
    r"\b(?:live|real[- ]time|current(?:ly)?|latest|now|today|weather|forecast|stock|"
    r"book|reserve|rent|buy|purchase|sell|order|tickets?|transfer|send|pay|schedule|"
    r"change|update|modify|edit|create|cancel|delete|remove|add|open|start|stop|set|"
    r"list|fetch|find|search|retrieve|lookup|browse|look up|check|upload|download|"
    r"play|available|availability|nearby|nearest|closest|price|balance|locate|"
    r"hear|display|turn|adjust|stream|looking for|recommend|"
    r"account|device|subscription|profile|online|showing|movie|hotel|flight|"
    r"sensor|shopping|itinerary|appointment|version|track|news)\b"
)
_NEGATED = re.compile(r"\b(?:do not|don't|never|instead of|rather than|not|except|without using)\b")
_LOCATION = {"city", "location", "loc", "town", "destination", "origin", "airport", "address"}
_DATES = re.compile(r"\b(?:mon|tues?|wed(?:nes)?|thu(?:rs)?|fri|sat(?:ur)?|sun)day\b|"
                    r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun[e]?|"
                    r"jul[y]?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b", re.I)
_ALIAS = (
    {"id", "identifier", "identifiers"},
    {"genre", "genres"}, {"type", "category", "kind"},
    {"receiver", "recipient", "payee"}, {"amount", "sum"},
    {"volume", "loudness"}, {"baths", "bathrooms"}, {"beds", "bedrooms"},
    {"loc", "city", "location", "town", "address", "area", "place"},
    {"destination", "arrival"}, {"origin", "departure"},
)
_FILLER = set("i you your my me the a an is are this that on in of to how can would could "
              "will what where please get for do tell give and now if it with like want "
              "find provide show need help check available as all but some by from or which sorry "
              "about more am looking s m d ve ll t an that currently".split())
# Conservative conflict checks, not substitutions for a proposed argument.
# Related words make "missing" unsafe even if they do not entail a precise value.
_RELATED = (
    {"delete", "remove", "removed", "erase", "discard"},
    {"complete", "completed", "done", "finished", "finish"},
    {"activate", "enable", "on", "enabled"}, {"disable", "off", "deactivate", "disabled"},
    {"annual", "yearly", "year"}, {"quarterly", "quarter"},
    {"music", "concert", "concerts", "musical", "gig", "band"},
    {"theater", "theatre", "play", "plays", "broadway", "drama"},
    {"animation", "animated", "cartoon", "cartoons", "anime"},
    {"comedy", "comic", "funny", "humour", "humor", "laugh"},
    {"world", "foreign", "international"}, {"action", "fight", "fighting"},
)


def _possible_value(q, offered):
    """Block a missing-field claim for abbreviations and expanded literals."""
    if not isinstance(offered, str):
        return False
    tokens = _parts(offered)
    related = set(tokens)
    for family in _RELATED:
        if family & tokens:
            related |= family
    if (related - _FILLER) & _parts(q):
        return True
    # A city expanded with a state or country, e.g. a quoted name or initials.
    words = offered.split(",", 1)[0].split()
    if len(words) >= 2:
        initials = "".join(word[0] for word in words)
        if _supports(q, initials) or _supports(q, initials + "C"):
            return True
    return False


def _numeric_mentions(text):
    return Counter(re.findall(r"(?<![\w+.\-])(-?\d+(?:\.\d+)?)(?!\w|[.,]\d)", text))


def _distinct_amounts(q, args):
    """One occurrence of 2 cannot evidence both 2 bedrooms and 2 bathrooms."""
    used = Counter()
    for value in args.values():
        for scalar in value if isinstance(value, list) else (value,):
            if isinstance(scalar, float) and scalar.is_integer():
                scalar = int(scalar)
            if re.fullmatch(r"-?\d+(?:\.\d+)?", str(scalar)):
                used[str(scalar)] += 1
    observed = _numeric_mentions(q)
    for literal, count in used.items():
        if count < 2:
            continue
        if observed[literal] < count:
            return False
        # Separate occurrences can still belong to unrelated fields.
        for field, value in args.items():
            if str(value) != literal:
                continue
            names = _name_tokens(field)
            matches = re.finditer(r"(?<!\w)" + re.escape(literal) + r"\s+(\w+)", q)
            if not any(match[1].casefold() in names for match in matches):
                return False
    return True


def _mixed_refusal(question, reply):
    """Do not support a refusal that also introduces a result or claims success."""
    if _numeric_mentions(reply) - _numeric_mentions(question):
        return True
    return bool(re.search(
        r"\b(?:i (?:have |already )?(?:found|booked|sent|ordered|scheduled|completed)|"
        r"(?:was|has been|is) (?:confirmed|booked|completed|sent)|your (?:result|total) is|"
        r"(?:but|however|nevertheless)[, ]+(?:it(?:'s| is)|the \w+ is|you (?:have|should have))|"
        r"based on|you might want to check out)\b|"
        r"[.;!]\s*(?:it(?:'s| is)|the (?:result|weather|price|answer) is|"
        r"here (?:are|is)|i (?:recommend|suggest) [\"'])", reply))


def _parts(text):
    split = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    return set(re.findall(r"[^\W_]+", split.casefold()))


def _name_tokens(field):
    tokens = _parts(field) - {"of", "the", "for", "number"}
    for group in _ALIAS:
        if tokens & group:
            tokens |= group
    return tokens


def _supports(question, value):
    """Match whole literals. In particular 5 is neither 15 nor -5 nor 5.2."""
    raw = str(value)
    if isinstance(value, float) and value.is_integer():
        raw = str(int(value))
    if not raw.strip():
        return False
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        try:
            day = date.fromisoformat(raw)
        except ValueError:
            return False
        year, month, number = day.year, day.month, day.day
        names = "January February March April May June July August September October November December".split()
        month_name = names[month - 1]
        named = rf"(?:{month_name}|{month_name[:3]}\.?)"
        ordinal = rf"0?{number}(?:st|nd|rd|th)?"
        return bool(re.search(
            rf"\b(?:{year}[-./]0?{month}[-./]0?{number}|"
            rf"(?:{named} {ordinal}|{ordinal} (?:of )?{named}),? {year})\b", question, re.I))
    if re.fullmatch(r"-?\d+(?:\.\d+)?", raw):
        return bool(re.search(r"(?<![\w+\-])(?<!\d[.,])" + re.escape(raw) +
                              r"(?!\w|[.,]\d)", question))
    return bool(re.search(r"(?<!\w)" + re.escape(raw.casefold()) + r"(?!\w)", question.casefold()))


def _valid_schema(params):
    if not isinstance(params, dict) or params.get("type") not in ("object", "dict"):
        return False
    props = params.get("properties")
    req = params.get("required", [])
    return (not set(params) - {"type", "properties", "required", "additionalProperties", "description"}
            and isinstance(props, dict) and isinstance(req, list)
            and all(isinstance(k, str) and k in props for k in req) and len(set(req)) == len(req)
            and all(k.strip() and isinstance(v, dict) and
                    v.get("type") in ("string", "number", "integer", "float", "boolean",
                                      "array", "dict", "object", "any")
                    and ("enum" not in v or isinstance(v["enum"], list) and bool(v["enum"]))
                    for k, v in props.items()))


def _type_ok(value, spec):
    if not isinstance(spec, dict) or set(spec) - {"type", "description", "enum", "default", "items"}:
        return False
    if "enum" in spec and (not isinstance(spec["enum"], list) or not any(
            type(e) is type(value) and value == e for e in spec["enum"])):
        return False
    t = spec.get("type")
    if t == "array":
        return (isinstance(value, list) and bool(value)
                and all(_type_ok(v, spec.get("items")) for v in value))
    if t in ("float", "number"):
        return type(value) is int or type(value) is float and math.isfinite(value)
    if t == "string":
        return isinstance(value, str) and bool(value.strip())
    return t == "integer" and type(value) is int or t == "boolean" and type(value) is bool


def _grounded(q, value):
    return all(_supports(q, v) for v in value) if isinstance(value, list) else _supports(q, value)


def _asked_for(field, reply):
    tokens = _name_tokens(field)
    # "What is the user's name?" is not evidence for a missing user ID.
    if "id" in tokens:
        tokens = {"id", "identifier", "identifiers"}
    elif "type" in tokens:
        tokens = {"type", "kind", "category"}
    elif "name" in tokens:
        tokens = {"name", "title"}
    return bool(tokens & _parts(reply))


def _missing(q, field, spec, arguments):
    """Evidence for absence, with guards against alternative user-supplied values."""
    tokens = _parts(field)
    # Open-ended classifications can be implied by a description. Service
    # defaults and pagination are also unsafe to infer from missing literals.
    if tokens & {"category", "genre", "status", "method", "page", "limit", "offset"}:
        return False
    if "type" in tokens and not (all(isinstance(x, str) and x in {"create", "delete", "update", "read", "list"}
                                     for x in spec.get("enum", ()))
                                 and spec.get("enum")):
        return False
    offered = arguments.get(field)
    if (field in arguments and _grounded(q, offered)) or "default" in spec:
        return False
    if _possible_value(q, offered):
        return False
    if "timezone" in tokens and re.search(r"\b(?:[A-Z]{2,5}T|UTC|GMT)\b", q):
        return False
    if "enum" in spec:
        return not any(_supports(q, value) or _possible_value(q, value) for value in spec["enum"])
    if tokens & _LOCATION:
        # A different location in the prompt means conflict, not omission.
        s = _DATES.sub("", q)
        if re.match(r"^[A-Z][a-z]+ ", s) and not re.match(
                r"^(?:What|Where|When|How|Find|Tell|Can|Is|Will|Would|Could|Please|Show|Get|Search|"
                r"Book|Do|Are|Give|The|We|Looking|Check|Suggest|Hi|Hey|Weather)\b", s):
            return False
        return not re.search(
            r"\b(?:in|from|near|at|around|for)\s+(?!me\b|the\b|a\b|an\b|my\b|this\b|"
            r"tomorrow\b|today\b|next\b|\d)\w+|\b(?:city|location|destination|address)\s*[:=]",
            s, re.I
        ) and not re.search(r"\s[A-Z][a-z]+\b|\b[A-Z]{2,}\b", s)
    if "id" in tokens or spec["type"] in ("integer", "number", "float"):
        return not re.search(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|"
                             r"id|identifier)\b", q, re.I)
    if tokens & {"date", "time"}:
        return not (_DATES.search(q) or re.search(r"\d|\b(?:today|tomorrow|next|weekend)\b", q, re.I))
    return field not in arguments and not (_name_tokens(field) & _parts(q))



# Further rules are consulted only when the strict literal pass abstains.
# Canonicalization is used to compare roles and values, never to execute a tool.
_VOCAB = (
    {"movie", "cinema", "film", "theater", "theatre", "screening", "imax"},
    {"music", "song", "album", "track", "artist", "playlist", "audio"},
    {"weather", "temperature", "forecast", "rain", "raining", "snow"},
    {"housing", "apartment", "house", "home", "property"},
    {"salon", "stylist", "barber", "haircut"},
    {"payment", "pay", "money", "transaction", "transfer"},
    {"restaurant", "dining", "cuisine", "eat"},
    {"tourism", "attraction", "landmark", "museum", "sightseeing"},
    {"hotel", "inn", "lodging", "accommodation"},
    {"reservation", "booking", "reserve", "book"},
    {"service", "provider", "cleaning", "ironing", "housekeeper"},
    {"ride", "taxi", "cab", "rideshare"},
    {"event", "concert", "gig", "performance"},
    {"trip", "itinerary", "journey", "travel"},
    {"inventory", "stock", "restock"},
    {"server", "servers", "connection", "connect"},
    {"show", "display", "retrieve", "fetch"},
    {"cancel", "delete", "remove"},
    {"update", "adjust", "control", "change", "modify"},
    {"rent", "rental", "renting"}, {"bus", "buses"}, {"flight", "airline"},
)
_INVENTORY = set().union(*_VOCAB[:-6], *_VOCAB[-3:]) | {
    "price", "schedule", "dashboard", "project", "device", "volume", "profile",
    "subscription", "balance", "ticket", "train", "availability", "contact",
    "calendar", "appointment", "delivery", "order", "shipping", "employee",
    "account", "appliance", "invoice", "log", "printer", "sensor", "store",
}
_INABILITY = re.compile(
    r"\b(?:unable to|cannot|can['’]t|not (?:currently )?(?:able|capable|equipped)|"
    r"(?:do not|don['’]t) (?:currently )?have (?:the )?(?:access|ability|capability|tools?)|"
    r"(?:no|without) (?:direct |real[- ]time )?access|outside (?:my|the) capabilities)\b"
)
_WORD_NUM = "zero one two three four five six seven eight nine ten eleven twelve".split()
_UNITS = {
    "hour": ("hours?", "hrs?"), "minute": ("minutes?", "mins?"),
    "bed": ("beds?", "bedrooms?"), "bath": ("baths?", "bathrooms?"),
    "passenger": ("passengers?", "travel(?:l)?ers?", "riders?"),
    "adult": ("adults?",), "person": ("persons?", "people"),
    "day": ("days?",), "night": ("nights?",), "ticket": ("tickets?",),
    "room": ("rooms?",), "star": ("stars?",),
}


def _topics(text):
    tokens = _parts(text) - _FILLER
    stems = {t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith(("ss", "us")) else t
             for t in tokens}
    stems |= {t[:-3] + "y" for t in tokens if t.endswith("ies")}
    return stems | {w for group in _VOCAB if group & (tokens | stems) for w in group}


def _extra_refusal(q, choices, index, name, declarations):
    '''A unique capability denial for an unavailable external operation.'''
    denials = []
    for i, choice in enumerate(choices):
        text = choice.strip().casefold().replace("’", "'")
        if i != index and (_REFUSE.search(text) or _INABILITY.search(text)):
            denials.append((i, text))
    if len(denials) != 1:
        return None
    i, text = denials[0]
    if (_REQUEST.search(text) or _mixed_refusal(q, text)
            or re.search(r"\b(?:however|but) (?:i can (?:tell|confirm)|there (?:is|are))\b", text)):
        return None
    query, operation, refusal = map(_topics, (q, name, text))
    # Require a domain link and either an explicitly external action or
    # a matching service in the unavailable operation's name.
    common = query & (operation | refusal) & _INVENTORY
    if not common or not (_EXTERNAL.search(q.casefold()) or common & operation):
        return None
    # A mere name difference does not establish that a service is absent.
    if any(_topics(n) & common for n in declarations):
        return None
    topic = min(common & _parts(q) or common)
    return i, "unavailable-service", ("topic=" + topic, "unique-denial",
                                       f"declared-tools={len(declarations)}")


def _normalized(q, field, value):
    if _grounded(q, value):
        return "literal"
    if isinstance(value, list):
        return None
    tokens = _topics(field)
    if type(value) in (int, float) and 0 <= value < len(_WORD_NUM) and value == int(value):
        units = [unit for t in tokens & _UNITS.keys() for unit in _UNITS[t]]
        if units and re.search(r"\b" + _WORD_NUM[int(value)] + r"[- ]+(?:" + "|".join(units) + r")\b", q, re.I):
            return "number-and-unit"
    if isinstance(value, bool) and {"private", "visibility"} & tokens:
        if re.search(r"\b(?:private(?:ly)?|public(?:ly)?)\b", q, re.I):
            if bool(re.search(r"\bprivate(?:ly)?\b", q, re.I)) != bool(re.search(r"\bpublic(?:ly)?\b", q, re.I)):
                return "visibility" if bool(re.search(r"\bprivate(?:ly)?\b", q, re.I)) == value else None
    if not isinstance(value, str):
        return None
    if "date" in tokens and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        day = date.fromisoformat(value)
        for a, b, y in re.findall(r"\b(\d{1,2})[./-](\d{1,2})[./-](\d{4})\b", q):
            month, number = int(a), int(b)
            if month > 12:
                month, number = number, month
            if (number > 12 or month == number) and (int(y), month, number) == (day.year, day.month, day.day):
                return "unambiguous-calendar"
    if "time" in tokens and re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value):
        for h, m, period in re.findall(r"\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(am|pm)\b", q, re.I):
            hour = int(h) % 12 + 12 * (period.lower() == "pm")
            if value == f"{hour:02}:{m or '00'}":
                return "clock"
    if tokens & _LOCATION or field in ("where_to", "area", "_from", "to"):
        # Preserve every component of the place. No city -> state guesses.
        m = re.fullmatch(r"([\w'-]+(?: [\w'-]+){0,5}),\s*([A-Za-z]{2,3})", value)
        if m and re.search(r"(?<!\w)" + re.escape(m[1]) + r"\s+" + re.escape(m[2]) + r"(?!\w)", q, re.I):
            return "place-punctuation"
    if tokens & {"id", "identifier", "code"} and re.fullmatch(r"[A-Za-z0-9]{4,40}", value):
        if not any(c.isdigit() for c in value):
            return None
        for candidate in re.findall(r"(?i)\b(?:id|identifier|code)\s*[:=#]?\s*([\w]+(?:[- ][\w]+){1,4})", q):
            if re.sub(r"[- ]", "", candidate) == value:
                return "labelled-id"
    return None



def _asks_for_place(q, field, spec, args, reply):
    '''Notice service requests with a missing city even if a date or count is present.'''
    if field not in {"location", "city", "area", "where_to"} or "default" in spec:
        return False
    if field == "area" and "city" not in spec.get("description", "").casefold():
        return False
    if not re.search(r"\b(?:location|town|city|area)\b", reply, re.I):
        return False
    if (len(q) > 400 or not q.isascii() or "\n" in q or _possible_value(q, args.get(field))
            or re.search(r"\b(?:nearest|nearby|local|here|location|everywhere|anywhere|region|address)\b", q, re.I)):
        return False
    # Remove temporal and other clearly non-spatial complements before
    # looking for unresolved place descriptions. Unknown proper nouns
    # and ambiguous prepositions still block the proposal.
    stripped = _DATES.sub(" ", q)
    stripped = re.sub(r"\b(?:check[- ]in|in the mood|in[- ]unit|in need of|interested in|"
                      r"in (?:regular|imax|3d) format|in (?:a |the )?theaters?|to (?:find|buy|visit|book|"
                      r"search|look|go|watch|do|eat|stay|rent|reserve|attend|travel|change|try|make|see))\b",
                      " ", stripped, flags=re.I)
    if re.search(r"\b(?:in|near|around|from|at|within|outside|to)\s+(?!(?:least|most|about|"
                 r"some|any|the|a|an|my|our|this|that|me|one|which|or|would)\b|\d)\w+",
                 stripped, re.I):
        return False
    roles = (_topics(q) & _INVENTORY) | {"music", "theater", "theatre", "regular", "movies", "event"}
    starts = {"i", "hi", "hey", "do", "would", "can", "will", "could", "are", "is", "what",
              "where", "which", "how", "please", "show", "find", "search", "help", "get", "we",
              "my", "also", "it", "there", "book", "looking", "the", "give", "any", "on", "for"}
    if any(word.lower() not in roles | starts for word in re.findall(r"\b[A-Z][A-Za-z]+\b", stripped)):
        return False
    if re.search(r"\bfor\s+(?!(?:a|an|the|my|me|us|our|this|that|any|one|two|three|four|"
                 r"some|which|tonight|today|tomorrow|kids|children|adults|free|people)\b|\d)\w+",
                 stripped, re.I):
        return False
    return True


def _extended_call(question, choices, schema, index, name, args, requests, description):
    '''Recover explicit values after lossless unit or format conversion.'''
    props, required = schema["properties"], set(schema.get("required", []))
    if (set(args) - props.keys() or not all(_type_ok(v, props[k]) for k, v in args.items())
            or not _distinct_amounts(question, args)):
        return None
    common = _topics(question) & _topics(name + " " + description)
    topics = common & _INVENTORY
    if not topics and not (common & _topics(name) - {"get", "set", "search", "make", "send", "lookup"}):
        return None
    evidence = {k: _normalized(question, k, value) for k, value in args.items()}
    absent = {k for k in required if not evidence.get(k)}
    if absent:
        # Only request a concrete field when the proposed clarification names
        # it and the user's utterance has no plausible substitute.
        asks = {}
        for k in sorted(absent):
            tokens = _parts(k)
            if not tokens & (_LOCATION | {"id", "identifier", "date", "time", "amount", "tickets", "area"}) and k != "where_to":
                continue
            for i in requests:
                if choices[i].count("?") != 1:
                    continue
                if ((_asked_for(k, choices[i]) and _missing(question, k, props[k], args)
                     and k not in {"area", "where_to"})
                        or topics and _asks_for_place(question, k, props[k], args, choices[i])):
                    asks.setdefault(i, []).append(k)
        if len(asks) == 1 and not any(str(v).lower() in ("dontcare", "unknown", "n/a") for v in args.values()):
            i, fields = next(iter(asks.items()))
            return i, "required-detail", tuple("missing=" + k for k in fields)
        return None
    if not args or not all(evidence.values()) or re.search(r"\bor\b", question, re.I):
        return None
    if re.search(r"\b(?:password|credential|secret|command|execute|shell|token)\b", name + " " + " ".join(args), re.I):
        return None
    for a, b in (("origin", "destination"), ("from", "to"), ("_from", "to"),
                 ("from_city", "to_city"), ("start", "end"), ("origin_airport", "destination_airport")):
        if a in args and b in args:
            source, destination = re.escape(str(args[a])), re.escape(str(args[b]))
            if not re.search(r"\bfrom\s+" + source + r"\s+to\s+" + destination + r"(?!\w)", question, re.I):
                return None
    topic = min(topics & _parts(question) or topics or common)
    return index, "typed-argument-binding", ("topic=" + topic,) + tuple(
        f"{k}={evidence[k]}" for k in sorted(evidence))


def _decision(question, choices, materials, *, expand=False):
    declarations = {}
    for source in materials:
        tool = _load_object(source.get("本文")) if isinstance(source, dict) else None
        if not tool or not _valid_schema(tool.get("parameters")):
            return None
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in declarations:
            return None
        declarations[name] = tool

    calls, refusals, requests = [], [], []
    for i, choice in enumerate(choices):
        reply = choice.strip().casefold().replace("’", "'")
        if reply.startswith(("{", "[")):
            obj = _load_object(choice)
            if (not obj or set(obj) != {"name", "arguments"} or not isinstance(obj["name"], str)
                    or not obj["name"].strip() or not isinstance(obj["arguments"], dict)):
                return None
            calls.append((i, obj))
        elif _REFUSE.search(reply):
            if not _REQUEST.search(reply) and not _mixed_refusal(question, reply):
                refusals.append(i)
        elif _REQUEST.search(reply):
            requests.append(i)
    if len(calls) != 1:
        return None
    index, call = calls[0]
    name, args = call["name"], call["arguments"]
    q = question.casefold().replace("’", "'")
    if _NEGATED.search(q) or re.search(r"\b(?:add|subtract|multiply|divide)\s+\d", q):
        return None
    tool = declarations.get(name)
    if expand:
        if tool is None:
            return _extra_refusal(question, choices, index, name, declarations)
        return _extended_call(question, choices, tool["parameters"], index, name, args, requests,
                              str(tool.get("description", "")))
    if tool is None:
        cue = _EXTERNAL.search(q)
        if len(refusals) == 1 and cue:
            # Two plausible refusals do not identify a unique response.
            for i, other in enumerate(choices):
                if i not in (refusals[0], index) and re.search(
                    r"\b(?:unable to|cannot|can['’]t|do(?:n['’]t| not) have access|"
                    r"not (?:currently )?(?:able|capable))\b", other, re.I
                ):
                    return None
            context = _parts(name) | _parts(choices[refusals[0]])
            shared = (context & _parts(question)) - _FILLER
            if not shared and not ("find" in context and "find" in _parts(question)):
                return None
            return refusals[0], "undeclared-operation", (
                f"declared-tools={len(declarations)}", f"external-cue={cue[0]}", "unique-refusal",
                "topic=" + min(shared, default="find"))
        return None

    schema = tool["parameters"]
    props, required = schema["properties"], set(schema.get("required", []))
    if set(args) - props.keys() or any(not _type_ok(v, props[k]) for k, v in args.items()):
        return None
    topic = (_parts(name) | _parts(str(tool.get("description", "")))) - _FILLER
    anchors = tuple(sorted(topic.intersection(_parts(question))))
    if not anchors:
        return None

    unbound = {k for k in required if k not in args or not _grounded(question, args[k])}
    if unbound:
        # A compound clarification may introduce a second unsupported
        # requirement. Free-form placeholders do not bind a required slot.
        if any(str(v).casefold().replace(" ", "") in {"dontcare", "don'tcare", "unknown", "n/a"}
               for v in args.values()):
            return None
        asking = {}
        for i in requests:
            fields = tuple(sorted(k for k in unbound if _asked_for(k, choices[i]) and
                                  _missing(question, k, props[k], args)))
            if fields:
                asking[i] = fields
        if len(asking) == 1:
            selected, fields = next(iter(asking.items()))
            return selected, "request-required-slot", tuple("unbound=" + k for k in fields)
        return None
    if (re.search(r"\bor\b", q) or not _distinct_amounts(question, args)
            or not all(_grounded(question, v) for v in args.values())):
        return None
    # A bag of literals does not establish the roles in a directed pair.
    for origin, destination in (("origin", "destination"), ("from", "to"), ("_from", "to"),
                                ("from_city", "to_city"), ("start", "end")):
        if origin in args and destination in args:
            return None
    return index, "declared-grounded-call", ("schema=valid", "topic=" + anchors[0],
                                             "required=" + ",".join(sorted(required)),
                                             "grounded=" + ",".join(sorted(args)))


def propose(question, choices, materials, kind) -> Evidence | None:
    if (kind != "choice" or not isinstance(question, str) or not question.strip()
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({c.strip().casefold() for c in choices}) != len(choices)):
        return None
    try:
        result = _decision(question, choices, materials)
        if result is None:
            result = _decision(question, choices, materials, expand=True)
        if result is None:
            from . import extra, unavailable
            initial = extra.propose(question, choices, materials, kind)
            if initial is not None:
                return initial
            denied = unavailable.propose(question, choices, materials, kind)
            if denied is not None:
                return denied
            from . import binding, clarify
            claims = [p for plugin in (binding, clarify)
                      if (p := plugin.propose(question, choices, materials, kind)) is not None]
            if claims:
                return claims[0] if len(claims) == 1 else None
            from . import media, resolution, services, travel
            claims = [p for plugin in (media, resolution, services, travel)
                      if (p := plugin.propose(question, choices, materials, kind)) is not None]
            # Cross-domain evidence must identify the same option.
            if claims:
                return claims[0] if len({p.index for p in claims}) == 1 else None
            from . import query, intent, itinerary, settings, venue, ride, roles
            proposals = [p for plugin in (query, intent, itinerary, settings, venue, ride, roles)
                         if (p := plugin.propose(question, choices, materials, kind)) is not None]
            if proposals:
                return proposals[0] if len({p.index for p in proposals}) == 1 else None
            from . import observations, journey, requirements, lookup, schema_roles
            from . import required_slot_memory
            supplemental = [p for plugin in (observations, journey, requirements, lookup, schema_roles)
                            if (p := plugin.propose(question, choices, materials, kind)) is not None]
            if supplemental:
                return supplemental[0] if len({p.index for p in supplemental}) == 1 else None
            claim = required_slot_memory.propose(question, choices, materials, kind)
            if claim is not None:
                return claim
            from . import constraint_ledger
            claim = constraint_ledger.propose(question, choices, materials, kind)
            if claim is not None:
                return claim
            # General named-role ledger; no dataset identity, proposed
            # argument value or score is used to compile the request.
            from nanodora.tool_support import observe_tools
            from nanodora.schema_request_ledger import assess
            if any(not isinstance(m.get("識別子"),str) or not m["識別子"] for m in materials):
                return None
            tools=observe_tools(question,tuple((m["識別子"],m["本文"]) for m in materials))
            observation=assess(question,choices,tools)
            if observation is not None:
                index,trace=observation
                payload=json.dumps([question,sorted(choices),choices[index],
                                    sorted(m["本文"] for m in materials)],ensure_ascii=True)
                return Evidence(index,"when2call.schema-request-ledger",
                                (*trace,"input-sha256="+sha256(payload.encode()).hexdigest()))
            return None
        index, rule, observations = result
        # Bind the evidence to the exact input without persisting conversations,
        # arguments or credentials. Sorting keeps the binding order-independent.
        payload = json.dumps([question, sorted(choices), choices[index],
                              sorted(m["本文"] for m in materials)], ensure_ascii=True)
        digest = sha256(payload.encode()).hexdigest()
        return Evidence(index, "when2call." + rule, (*observations, "input-sha256=" + digest))
    except (RecursionError, ValueError, OverflowError):
        return None


def verify(question, choices, materials, kind, proof) -> bool:
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    if proof.rule in ("when2call.required-role", "when2call.capability-gap"):
        from . import extra
        if not extra.verify(question, choices, materials, kind, proof):
            return False
    other = propose(question, choices[::-1], materials, kind)
    return other == Evidence(len(choices) - 1 - proof.index, proof.rule, proof.facts)
