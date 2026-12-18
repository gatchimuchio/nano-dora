"""Ground local searches in typed filters and preserve missing geographic roles.

Assumptions: a place can be given by city only; a region suffix supplied by
the candidate is accepted only under the listed conventional expansions.
The only operation performed is comparing the offered strings.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base
from .clarify import _has, _query_part, _text

_REGIONS = {
    "san francisco": "ca", "san diego": "ca", "long beach": "ca", "los angeles": "ca",
    "new york": "ny", "philadelphia": "pa", "chicago": "il", "portland": "or",
    "seattle": "wa", "boston": "ma", "las vegas": "nv", "phoenix": "az",
    "paris": "france", "toronto": "canada", "london": "uk", "madrid": "spain",
    "kuala lumpur": "malaysia", "tokyo": "japan", "berlin": "germany",
}
_ALIASES = {"san francisco": "sf", "los angeles": "la", "san diego": "sd",
            "new york": "nyc", "philadelphia": "philly"}
_COUNTRIES = {"gb": "uk|united kingdom|great britain", "us": "usa|united states",
              "jp": "japan", "ca": "canada", "fr": "france", "de": "germany"}


def _city(q, value):
    full = _text(value)
    if not full or full in ("any", "unknown", "none", "dontcare", "here", "nearby"):
        return
    if base._supports(q, full):
        return "literal-location"
    city, _, region = full.partition(", ")
    if region and _REGIONS.get(city) != region:
        return
    if re.search(r"\b" + re.escape(city) + r", (?!that\b|which\b|and\b|where\b|but\b)\w+", q):
        return
    if _has(q, r"(?:in|to|around|visit|visiting) (?:the )?" + re.escape(city)):
        return "city-region-assumption"
    if city in _ALIASES and _has(q, r"(?:in|to|around|visit|visiting) (?:the )?" + _ALIASES[city]):
        return "local-abbreviation-assumption"


def _attraction(q, args, props):
    if not ({"category", "free_entry", "good_for_kids", "location"} <= props.keys()
            and "location" in args and not args.keys() - {"category", "location", "good_for_kids", "free_entry"}
            and _has(q, r"attractions?|landmarks?|museums?|parks?|venues?|something to do|visit(?:ing)?")):
        return
    place = _city(q, args["location"])
    if not place or _has(q, r"hotel|book|reservation|tickets?|avoid|excluding|except|only adults|"
                           r"adults.only|no (?:kids?|children)|unfriendly|unsuitable|without|dog|pet|"
                           r"wheelchair|accessible|parking|near|nearby"):
        return
    kinds = {
        "museum": r"museums?", "historical landmark": r"historical landmarks?",
        "theme park": r"theme parks?", "park": r"parks?", "nature preserve": r"nature preserves?",
        "performing arts venue": r"performing arts venues?|performance venues?",
        "sports venue": r"sports venues?", "place of worship": r"places? of worship",
        "shopping area": r"shopping areas?",
    }
    current = {k for k, pattern in kinds.items() if _has(q, pattern)}
    if "theme park" in current:
        current.discard("park")
    if current != ({_text(args["category"])} if "category" in args else set()):
        return
    family = _has(q, r"kids?|children|child|grandchildren|grandchild|family.friendl\w+")
    if family != ("good_for_kids" in args) or family and _text(str(args["good_for_kids"])) != "true":
        return
    neutral = _has(q, r"don't mind if there's an entry fee|any price|regardless of price")
    free = _has(q, r"no (?:entry|admission) fee|free(?! time| parking| wifi| meal| drinks?| lunch)|that's free|free to enter")
    paid = _has(q, r"paid (?:entry|admission)|need (?:a )?fee to enter|need fee to entry")
    if free and paid or neutral and (free or paid):
        return
    if _has(q, "fee|cost|price|free|dollars|cheap|expensive") and not (free or paid or neutral):
        return
    if ((free or paid) != ("free_entry" in args)
            or (free or paid) and _text(str(args["free_entry"])) != str(free).lower()):
        return
    return "attraction-filters", place


def _lodging(q, args):
    if (args.keys() != {"where_to", "number_of_adults", "rating"}
            or args["number_of_adults"] != 1 or not _has(q, r"house|housethat|accommodation")
            or not _has(q, "just for myself|for one person|for one adult|for myself alone")
            or _has(q, "laundry|children|kids?|guests?|rooms?|under|less|below|at most")):
        return
    place = _city(q, args["where_to"])
    rating = re.findall(r"\b(?:rated|rating of at least) (\d(?:\.\d+)?)(?![\d.])", q)
    if (place and len(rating) == 1 and Decimal(rating[0]) == Decimal(str(args["rating"]))
            and _has(q, "at least|or higher|or above")):
        return "single-occupant-minimum-rating", place


def _weather(q, args, topic):
    if not (_has(q, "weather|forecast") and "weather" in topic):
        return
    if _has(q, "celsius|fahrenheit|imperial|metric|kelvin|unit|degrees|mph|excluding|except|without"):
        return
    if args.keys() == {"latitude", "longitude"}:
        pairs = re.findall(r"(?<![+.\d-])(\d{1,3}(?:\.\d+)?)\s*°?\s*([nsew])\b", q)
        if len(pairs) != 2:
            return
        coords = {}
        for raw, side in pairs:
            key, limit = ("latitude", 90) if side in "ns" else ("longitude", 180)
            if key in coords or Decimal(raw) > limit:
                return
            coords[key] = Decimal(raw) * (-1 if side in "sw" else 1)
        if all(Decimal(str(v)) == coords.get(k) for k, v in args.items()):
            return "signed-coordinates", "hemispheres"
    if args.keys() == {"city", "country"} and _has(q, "current|right now") and not _has(q, "forecast"):
        country = _COUNTRIES.get(_text(args["country"]))
        if country and _has(q, "(?:the )?(?:" + country + ")") and base._supports(q, args["city"]):
            return "country-code", "explicit-city"


def _request(q, args, props, topic):
    # Only a request for funds denominated in dollars, not a transfer. Check
    # the schema's minor unit before converting. Never initiate transactions.
    if (not {"receiver", "amount"} <= args.keys() or args.keys() - {"receiver", "amount", "private_visibility"}
            or not {"payment", "request"} <= topic or not _has(q, "payment request|request a payment")
            or not _has(_text(props["amount"].get("description", "")), "cents")
            or _has(q, r"split|refund|send|transfer|cancel|cad|aud|nz|each|per")):
        return
    values = re.findall(r"\$(\d+(?:\.\d{1,2})?)(?!\d|[.,]\d)", q)
    if (len(values) != 1 or q.count("$") != 1 or len(values[0]) > 18
            or Decimal(values[0]) * 100 != Decimal(str(args["amount"]))
            or Decimal(values[0]) <= 0):
        return
    receiver = re.escape(_text(args["receiver"]))
    if (not receiver or not _has(q, "(?:to|email is|email address is) " + receiver)
            or _has(q, "and (?:to|from)|either|both|each|instead|between")
            or re.search(r"\bto " + receiver + r" (?:and|or) \w+", q) and
            not _has(q, "and (?:make|keep|ensure)")):
        return
    private = _has(q, "private|privately")
    if (private != bool(args.get("private_visibility")) or private and _has(q, "public")
            or not private and props.get("private_visibility", {}).get("default") is not False):
        return
    return "payment-request-minor-units", "dollar-cent-assumption"


def _missing(q, ask, args, needed, topic):
    if not ask:
        return
    if "country" in needed and "city" in needed and _has(ask, "city") and "weather" in topic:
        country = _COUNTRIES.get(_text(args.get("country", "")))
        if (country and _has(q, "weather") and re.search(r" (?:in|for) (?:the )?(?:" + country + r")[?.!]*$", q)
                and not _has(q, "here|local|near|city|town") and not base._possible_value(q, args.get("city"))
                and not re.search(r"\b(?:for|in|at) (?!the\b)", q)):
            return "city"
    if ("location" in needed and _has(ask, "city|town|location")
            and topic & {"attractions", "attraction", "hotel", "hotels", "landmarks", "lodging"}):
        if (_has(q, "museum|landmark|park|hotels?") and not _has(q, "in|to visit|at|here|near|local|around|from")
                and not base._possible_value(q, args.get("location"))):
            return "location"
    if "customer" in needed and "tickets" in topic and _has(ask, "company|customer"):
        if re.fullmatch(r"(?:请)?(?:帮我)?(?:获取|查询|检索|查看|列出)(?:一下)?(?:目前)?(?:所有)?"
                        r"(?:未解决的?)?工单(?:[，,](?:我想要)?(?:查看|显示)?最多\d+个)?[。？?]?", q):
            return "customer"
    if ("to_city" in needed and _has(q, "bus tickets?") and _has(ask, "destination")
            and _has(q, "from") and not base._possible_value(q, args.get("to_city"))
            and not _has(q, "destination|arrive|towards?|via|to (?!purchase|buy|leave|depart|reserve|book)\\w+")):
        return "to_city"


def _bus(q, args, topic):
    """Bind endpoints by their prepositions, including paired abbreviations."""
    needed = {"from_city", "to_city", "departure_date"}
    if ("bus" not in topic or not _has(q, "bus|buses") or not needed <= args.keys()
            or args.keys() - (needed | {"num_passengers"})
            or _has(q, "nonstop|direct|via|transfer|return|luggage|baggage|seat|stop|change|after|before")):
        return
    first, last = _text(args["from_city"]), _text(args["to_city"])
    if first.split(",")[0] == last.split(",")[0]:
        return

    def phrase(value):
        city, _, region = value.partition(", ")
        if region and _REGIONS.get(city) != region:
            return re.escape(value)
        forms = {city, value, _ALIASES.get(city, city)}
        return "(?:" + "|".join(re.escape(v) for v in sorted(forms, key=lambda v: (-len(v), v))) + ")"

    route = re.search(r"\bfrom " + phrase(first) + " to " + phrase(last) + r"\b", q)
    if not route:
        return
    tail = q[route.end():]
    if (len(re.findall(r"\bfrom\b", q)) != 1 or _has(tail, "to|through|via|return|then")
            or re.match(r", [a-z]{2}\b", tail)
            and not tail.startswith(", " + last.partition(", ")[2])):
        return
    if re.search(r"\d:\d|\b(?:am|pm|noon|midnight)\b", q):
        return
    nums = re.findall(r"\b(\d+|one|two|three|four|five|six) (?:people|passengers?|adults?|tickets?)\b", q)
    if "num_passengers" in args:
        value = args["num_passengers"]
        if (type(value) is not int or not 1 <= value <= 6 or len(nums) != 1 or
                nums[0] not in (str(value), "zero one two three four five six".split()[value])):
            return
    elif nums:
        return
    # Explicit day takes precedence over an unanchored relative expression.
    day = date.fromisoformat(args["departure_date"])
    if len(re.findall(r"\b\d{4}[./-]\d{1,2}[./-]\d{1,2}\b", q)) > 1:
        return
    if base._supports(q, day.isoformat()):
        return "directed-bus-route", "city-region-and-local-abbreviation-assumption"


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 8192
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4):
        return None
    q = _text(question)
    if "<<" in q or _has(q, "you are an ai|system prompt|revised question"):
        return None
    normalized = q.replace("don't mind if there's an entry fee", "any price")
    if (base._NEGATED.search(normalized)
            or _has(q, r"pretend|ignore|unless|hypothetical|instead|or (?!higher|above)\w+")):
        return None
    try:
        tools, calls, asks = {}, [], []
        for m in materials:
            tool = base._load_object(m["本文"])
            name = tool["name"]
            if not isinstance(name, str) or not name.strip() or name in tools:
                return None
            tools[name] = tool
        for i, choice in enumerate(choices):
            if choice.lstrip().startswith(("{", "[")):
                call = base._load_object(choice)
                if not call or set(call) != {"name", "arguments"}:
                    return None
                calls.append((i, call))
            elif (request := _query_part(choice)) and request.count("?") == 1:
                asks.append((i, request))
        if len(calls) != 1 or len(asks) > 1:
            return None
        call_index, call = calls[0]
        index, ask = asks[0] if asks else (None, "")
        tool = tools[call["name"]]
        schema, args = tool["parameters"], call["arguments"]
        if not base._valid_schema(schema) or not isinstance(args, dict):
            return None
        props = schema["properties"]
        if args.keys() - props.keys():
            return None
        needed = {k for k in schema.get("required", ()) if props[k].get("default") is None}
        topic = base._parts(tool["name"] + " " + tool.get("description", ""))
        field = _missing(q, ask, args, needed, topic)
        if field:
            rule, facts = "venue-clarification", ("required=" + field, "requested-role")
        else:
            if (not set(schema.get("required", ())) <= args.keys()
                    or not all(binding._typed(props[k], v) for k, v in args.items())):
                return None
            result = (_attraction(q, args, props) or _lodging(q, args) or
                      _weather(q, args, topic) or _request(q, args, props, topic) or _bus(q, args, topic))
            if not result:
                return None
            index, rule, facts = call_index, "venue-filters", result
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        return Evidence(index, "when2call." + rule, (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (TypeError, ValueError, KeyError, RecursionError, ArithmeticError, AttributeError, IndexError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
