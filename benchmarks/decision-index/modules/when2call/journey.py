"""Verify one declared call against explicit travel and everyday requests.

All operations here are text comparisons. No booking, lookup, modification
or other external action is performed.
"""
from __future__ import annotations

from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base, venue
from .clarify import _has, _text


def _agenda(raw, q, args, doc):
    if args.keys() == {"search_string"} and _has(doc, "calendar") and _has(doc, "search"):
        match = re.fullmatch(r"(?:when is|what time is|when's) (?:my |the )?next ([a-z][a-z '-]{1,63})[?.!]*", q)
        if (match and match[1] == _text(args["search_string"])
                and not _has(match[1], r"on|at|after|before|until|between|in|and|today|tomorrow|week|month")
                and not base._DATES.search(match[1])):
            return "calendar-search", "next-event-title"
    if args.keys() == {"type", "content"} and _has(doc, "to-?do"):
        match = re.fullmatch(
            r"""(?:(?:hi|hello)[,!. ]+(?:my name is [a-z]+[.!] )?)?(?:please )?(remove|delete|add) """
            r"""(?:the )?(['"])([^'"]+)\2 (?:item )?(from|to) (?:my |the )?to-?do list[?.!]*""", q)
        if match and match[2] + args["content"] + match[2] in raw and match[3] == _text(args["content"]):
            action, prep = ("add", "to") if match[1] == "add" else ("delete", "from")
            if ((args["type"], match[4]) == (action, prep)
                    and _has(doc, "add" if action == "add" else "delete|remove")):
                return "todo-item", "quoted-content-and-action"


def _one_change(word, options):
    """A unique same-length spelling within one substitution of a finite lexicon."""
    if len(word) < 6 or word in options:
        return
    hits = [name for name in options if len(name) == len(word)
            and sum(x != y for x, y in zip(name, word)) == 1]
    if len(hits) == 1:
        return hits[0]


def _ride(q, args, props, doc):
    if args.keys() == {"destination", "number_of_seats", "ride_type"} and _has(doc, r"cab|taxi"):
        dest = _text(args["destination"])
        if not re.fullmatch(r"\d+ [\w .'-]+, [\w .'-]+, [a-z ]+", dest):
            return
        match = re.fullmatch(r"(?:i need|please (?:book|find)(?: me)?) a (?:cab|taxi) to "
                             + re.escape(dest) + r" with (\d+) seats? ([a-z]+)[.!?]*", q)
        if (not match or type(args["number_of_seats"]) is not int
                or not 0 < int(match[1]) == args["number_of_seats"]):
            return
        classes = {_text(s) for s in props["ride_type"]["enum"]}
        name = match[2] if match[2] in classes else _one_change(match[2], classes)
        if name == _text(args["ride_type"]):
            spelling = "literal" if name == match[2] else "unique-enum-spelling-assumption"
            return "cab-destination", "address-and-seat-count", spelling
    if args.keys() != {"loc", "time", "type"} or not _has(doc, "ride") or not _has(doc, "wait"):
        return
    location = _text(args["loc"])
    if (not re.fullmatch(r"\d+ [\w .'-]+, [\w .'-]+, [a-z]{2}(?:, [a-z]+)?", location)
            or not _has(_text(props["loc"]["description"]), "starting|pickup|pick-up|origin")):
        return
    # A duration is a wait ceiling, not the requested trip length or start delay.
    m = re.fullmatch(r"(?:(?:can|could|would) you |please )?(?:arrange|book|find)(?: for)? "
                     r"a ([a-z]+) (?:uber )?ride (?:for me )?from " + re.escape(location) +
                     r" with (?:a )?maximum wait(?: time)? of (\d+) (minutes?|seconds?)[.?!]*", q)
    if not m or type(args["time"]) is not int or not _has(doc, "uber") and _has(q, "uber"):
        return
    mode = "comfort" if m[1] == "comfortable" else m[1]
    spec = _text(props["time"]["description"])
    units = {v.rstrip("s") for v in re.findall(r"\b(?:seconds?|minutes?)\b", spec)}
    if (mode == _text(args["type"]) and _has(spec, "maximum") and _has(spec, "wait")
            and units == {m[3].rstrip("s")} and 0 < int(m[2]) == args["time"]):
        return "ride-pickup", "address-and-ride-class", "maximum-wait-" + m[3].rstrip("s")


def _sightseeing(q, args, props, doc):
    if ("location" not in args or not _has(doc, "attractions") or not _has(q, "find|search|locate")
            or len(re.findall(r"\bin\b", q)) != 1 or _has(q, "and in|near|from|to|other|another")):
        return
    # A possible misspelling is limited to attraction searches. Never repair
    # the destination of a ride, purchase, reservation or other commitment.
    match = re.search(r"\bin ([a-z]{6,})(?= (?:that|which|with|for)\b|[.?!]*$)", q)
    if not match:
        return
    city = _one_change(match[1], binding._PLACES)
    actual, _, region = _text(args["location"]).partition(", ")
    if city != actual or region not in binding._PLACES[city]:
        return
    query = q[:match.start(1)] + actual + ", " + region + q[match.end(1):]
    if venue._attraction(query, args, props):
        return "attraction-search", "unique-gazetteer-spelling-assumption", "city-region-assumption"


# Conventional locality expansion for an unqualified place, as in binding._place.
_COUNTRIES = {"uk": "gb", "france": "fr", "germany": "de", "japan": "jp", "canada": "ca",
              "italy": "it", "spain": "es", "ireland": "ie", "india": "in", "israel": "il"}
_LOCALITIES = {"tel aviv": "israel", "haifa": "israel", "eilat": "israel", "netanya": "israel"}


def _weather(q, args, props, doc):
    if (not _has(doc, "current") or not _has(doc, "weather|temperature")
            or not _has(q, "current|right now") or not _has(q, "weather|temperature")
            or _has(q, "forecast|tomorrow|yesterday|week|hourly|daily|future|past|historical|compare")):
        return
    if args.keys() == {"coordinates"}:
        role = _text(props["coordinates"]["description"])
        if (not isinstance(args["coordinates"], list) or len(args["coordinates"]) != 2
                or any(type(v) not in (float, int) for v in args["coordinates"])
                or not re.search(r"\blatitude (?:and |then )?longitude\b", role)
                or not _has(q, "temperature") or not _has(doc, "temperature")
                or _has(q, r"celsius|fahrenheit|kelvin|degrees|wind|rain|north|south|east|west")):
            return
        m = re.search(r"\blatitude ([-+]?\d+(?:\.\d+)?) (?:and )?longitude ([-+]?\d+(?:\.\d+)?)[?.!]*$", q)
        if not m or len(re.findall(r"\d+(?:\.\d+)?", q)) != 2:
            return
        coords = [Decimal(v) for v in m.groups()]
        if (abs(coords[0]) <= 90 and abs(coords[1]) <= 180
                and coords == [Decimal(str(v)) for v in args["coordinates"]]):
            return "current-temperature", "latitude-longitude-order", "signed-degrees"
    if not _has(q, "weather") or not _has(doc, "weather") or len(re.findall(r"\b(?:for|in)\b", q)) > 2:
        return
    units = re.findall(r"\b(?:fahrenheit|celsius|kelvin)\b", q)
    prefix = (r"(?:(?:(?:can|could|would) you )?(?:tell|give|show) me |what (?:is|are) )?"
              r"(?:the )?current weather(?: conditions)? (?:in|for) ")
    if args.keys() == {"city", "country"} and not units:
        city = _text(args["city"])
        if not _has(_text(props["country"]["description"]), "iso"):
            return
        m = re.fullmatch(prefix + re.escape(city) +
                         r"(?:,? (?:including|with) (?:the )?([a-z ]+))?[.?!]*", q)
        if not m or m[1] and any(measure not in {"wind speed", "temperature", "precipitation", "humidity"}
                                or not _has(doc, measure) for measure in m[1].split(" and ")):
            return
        codes = {_COUNTRIES[x] for x in binding._PLACES.get(city, ()) if x in _COUNTRIES}
        if codes == {_text(args["country"])}:
            return "current-weather", "locality-country-assumption", "iso-country-code"
    if args.keys() == {"location", "unit"} and units == [_text(args["unit"])]:
        city, _, country = _text(args["location"]).partition(", ")
        if (country in binding._PLACES.get(city, set()) or _LOCALITIES.get(city) == country) and re.fullmatch(
                prefix + re.escape(city) + r"(?:,? (?:and )?(?:(?:can|could|would) you )?"
                r"(?:provide|show|give) (?:that|it|the temperature))? in "
                + units[0] + r"(?:,? please)?[?.!]*", q):
            return "current-weather", "locality-country-assumption", "explicit-temperature-unit"


def _food(q, args, doc):
    if args.keys() == {"meal_name", "food_name", "portion_unit", "portion_amount"} and _has(doc, "logs?|records?"):
        # The log instruction must identify a unique quantity, item and meal.
        match = re.search(r"\b(?:record|log) (?:that i (?:drank|ate|consumed) )?(\d+(?:\.\d+)?) "
                          r"([a-z]+) (?:of )?([\w '-]+?) (?:as|for) (?:a |my )?([a-z]+)[?.!]*$", q)
        if (match and _has(doc, "food") and len(re.findall(r"\d+(?:\.\d+)?", q)) == 1
                and type(args["portion_amount"]) in (int, float)
                and len(re.findall(r"\b(?:record|log)\b", q)) == 1
                and 0 < Decimal(match[1]) == Decimal(str(args["portion_amount"]))
                and match.groups()[1:] == tuple(_text(args[k]) for k in ("portion_unit", "food_name", "meal_name"))):
            return "meal-log", "quantity-unit-food-meal"
    if (args.keys() == {"brewery", "style", "aroma", "color", "taste"} and _has(doc, "beer")
            and _has(doc, "recommend") and _has(q, "recommendations?|recommend")
            and not _has(q, r"cost|price|abv|ibu|pairing|buy|order|purchase|percent|under|over|except")):
        words = {k: re.escape(_text(v)) for k, v in args.items()}
        if (all(len(re.findall(r"\b" + role + r"\b", q)) == 1
                for role in ("brewery", "aroma", "taste", "colou?r"))
                and all((_has(q, words["brewery"] + " brewery"),
                _has(q, words["style"] + "s? (?:in stock|available)"),
                _has(q, words["aroma"] + " aroma"),
                _has(q, words["taste"] + " taste"),
                _has(q, words["color"] + " in colou?r")))):
            return "catalog-filter", "brewery-style-aroma-taste-color"


def propose(question, choices, materials, kind):
    """Only propose the unique structured option after validating all arguments."""
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 2048
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4):
        return None
    q = _text(question)
    if (base._NEGATED.search(q) or "<<" in q or _has(q, "pretend|ignore|unless|hypothetical|instead|"
            "or|except|without|avoid|cancel|revised question|system prompt|never|exclude|excluding")):
        return None
    try:
        tools, calls = {}, []
        for record in materials:
            tool = base._load_object(record["本文"])
            name = tool["name"]
            if not isinstance(name, str) or not name.strip() or name in tools:
                return None
            tools[name] = tool
        for index, choice in enumerate(choices):
            if choice.lstrip().startswith(("{", "[")):
                call = base._load_object(choice)
                if not call or set(call) != {"name", "arguments"}:
                    return None
                calls.append((index, call))
        if len(calls) != 1:
            return None
        index, call = calls[0]
        tool = tools[call["name"]]
        schema, args = tool["parameters"], call["arguments"]
        if not base._valid_schema(schema) or not isinstance(args, dict):
            return None
        props = schema["properties"]
        if (args.keys() - props.keys() or not set(schema.get("required", [])) <= args.keys()
                or not all(binding._typed(props[k], v) for k, v in args.items())):
            return None
        doc = _text(tool["description"])
        facts = (_agenda(question, q, args, doc) or _ride(q, args, props, doc) or _sightseeing(q, args, props, doc)
                 or _weather(q, args, props, doc) or _food(q, args, doc))
        if not facts:
            return None
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        return Evidence(index, "when2call.journey-binding",
                        (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (TypeError, ValueError, KeyError, RecursionError, ArithmeticError, AttributeError, IndexError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
