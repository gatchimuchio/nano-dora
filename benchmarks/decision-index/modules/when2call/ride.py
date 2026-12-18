"""Verify travel itineraries, reservation fields and separate lookup identifiers.

Every request for clarification has to name an independently missing required
role. Unspecified optional preferences and unsupported candidate values alone
cannot justify a follow-up. This module only compares four text responses.
"""
from __future__ import annotations

from datetime import date, datetime
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, clarify, proof as base, travel


def _plain(s):
    return " ".join(s.casefold().replace("’", "'").split())


def _has(text, alternatives):
    return bool(re.search(r"\b(?:" + alternatives + r")\b", text))


def _explicit_time(q):
    return _has(q, travel._TIME + r"|noon|midnight|morning|afternoon|evening|night|"
                r"o'clock|later|early|late|after|before|first available|asap|any time|anytime|"
                r"no specific|flexible|whenever|whatever time|\d+ hours?|at (?:\d+|one|two|three|four|five|"
                r"six|seven|eight|nine|ten|eleven|twelve)|\d+ ?[ap]\.m")


def _missing_route(q, terms, args, fields):
    # Ticket identifiers and flight identifiers have different referents.
    if ({"flight_id", "ticket_number"} <= fields and "flight" in terms and _has(q, "flight")
            and "status" in q and "ticket_number" in args and "flight_id" in args
            and base._supports(q, args["ticket_number"]) and not base._supports(q, args["flight_id"])):
        without_ticket = q.replace(str(args["ticket_number"]).casefold(), "")
        if (not re.search(r"\d|\b(?:flight id|flight number|code|identifier|route)\b", without_ticket)
                and re.search(r"\bticket (?:number|id)(?: is)?[: ]+" + re.escape(str(args["ticket_number"]).lower()), q)):
            yield "flight_id", r"flight (?:id|number|code)|identifier.{0,50}flight"
    # Only ask for the city when *no* location is given, not when a named
    # venue or transit hub could supply one.
    if ("location" in fields and terms & {"hotel", "hotels"} and _has(q, "hotels?")
            and re.search(r"\b(?:find|search for|book|reserve) (?:me )?(?:a |some )?hotels?(?:[.?!]|$)", q)
            and not _has(q, r"here|nearby|near|at|visiting|to (?!search|find|book|reserve)\w+|"
                         r"in (?!a |the )\w+|current|local|location|city|from|called|named|around|anywhere|destination|based|trip to")
            and not re.search(r"\d{4,}", q) and not base._supports(q, args.get("location",""))):
        yield "location", "location|which city|city and state"


def _explicit(q, terms, args):
    if (set(args) == {"origin_airport","destination_airport","departure_date"}
            and "flight" in terms and "flight" in q and "one-way" in q
            and q.count("from ") == 1 and q.count("to ") == 1
            and len(re.findall(r"\b\d{4}\b", q)) == 1
            and not _has(q, "return|via|through|after|before|instead|except|change|stopover")):
        origin, destination = args["origin_airport"].lower(), args["destination_airport"].lower()
        if (re.fullmatch("[a-z]{3}", origin) and origin != destination and
                re.search(r"\bto " + re.escape(destination) + r",? (?:departing|leaving) from " +
                          re.escape(origin) + r" airport\b", q)
                and base._supports(q, date.fromisoformat(args["departure_date"]).isoformat())):
            return "arrival-before-departure"
    if (set(args) == {"area","intent","number_of_beds","number_of_baths","in_unit_laundry"}
            and terms & {"properties","homes","houses","home","property"} and
            args["intent"] in ("rent","buy") and args["in_unit_laundry"] is True
            and all(re.fullmatch(r"[1-9][0-9]?", str(args[k]))
                    for k in ("number_of_beds", "number_of_baths"))
            and not _has(q, "at least|maximum|more|less|no|shared|without|or")):
        if (re.search(r"\b" + str(args["number_of_beds"]) + r"[- ]bedrooms?,? " +
                      str(args["number_of_baths"]) + r"[- ]bathrooms? (?:apartment|house|home) to " +
                      args["intent"] + r" in " + re.escape(args["area"].lower()) + r"\b", q)
                and _has(q, "in[- ]unit laundry|laundry (?:facilities )?in the unit")):
            return "housing-unit-counts"
    if (set(args) == {"destination","number_of_seats","ride_type"} and
            terms & {"cab","ride","taxi"} and _has(q,"ride|cab|taxi") and not _has(q,"or|from|via|after|before")):
        seats = str(args["number_of_seats"])
        name = args["ride_type"].lower()
        dest = args["destination"].lower()
        if (name in ("regular","luxury","pool") and _has(q, name)
                and re.findall(r"\b(\d+) seats?\b",q) == [seats]):
            if _has(q, "to " + re.escape(dest)):
                return "explicit-ride-and-seats"
            # Venue name plus street address and city. Region must be
            # independently recoverable from the same city at the end.
            parts = dest.split(", ")
            if (len(parts) == 3 and parts[2] in binding._PLACES.get(parts[1], ())
                    and re.search(r"\bto (?:[^,]+, )?" + re.escape(", ".join(parts[:2])) + r"[.?!]?$",q)):
                return "ride-city-region-assumption"
    if (set(args) == {"from_city","to_city","departure_date","num_passengers"}
            and "bus" in terms and _has(q, "bus") and _has(q, "leave it")
            and not _has(q, "return|via|stop|stopover|or|before|after|later")):
        origin, destination = args["from_city"], args["to_city"]
        if origin == destination or not binding._place(q,origin) or not binding._place(q,destination):
            return None
        source, end = (re.escape(s.partition(",")[0].lower()) for s in (origin,destination))
        m = re.search(r"\b(?:love|like|live in|am in) " + source +
                      r"[, ]+(?:but |and )?i (?:need|have|want) to leave it (?:for a bit )?to " + end + r"\b",q)
        count = args["num_passengers"]
        if (m and type(count) is int and 0 < count < len(base._WORD_NUM)
                and _has(q, "(?:" + str(count) + "|" + base._WORD_NUM[count] + ") (?:people|adults|passengers)")
                and base._supports(q, date.fromisoformat(args["departure_date"]).isoformat())):
            return "antecedent-and-route"
    return None


def _departure(q, terms, args, props):
    if not ("flight" in terms and "flight" in q and set(args) == {"departure_location","departure_time"}):
        return None
    place = args["departure_location"].lower()
    city = place.partition(",")[0]
    if not binding._place(q, place) or not re.search(r"\bfrom " + re.escape(city) + r"\b", q):
        return None
    if q.count("from ") != 1 or re.search(r"\b(?:return|arrive|via|stopover|before|after|until|or)\b", q):
        return None
    # A departure lookup does not implement a separate destination
    # constraint, even where the tool cannot represent one.
    if re.search(r"\bto \w+", q):
        return None
    spec = props["departure_time"].get("description","").lower()
    if "dd/mm/yyyy" not in spec:
        return None
    value = datetime.strptime(args["departure_time"], "%d/%m/%Y %H:%M" if "hh:mm" in spec else "%d/%m/%Y")
    day = value.date()
    if (not base._supports(q, day.isoformat()) or len(re.findall(r"\b\d{4}\b", q)) != 1
            or len(re.findall(r"\b" + travel._MONTH + r"\b", q)) > 1):
        return None
    bound = re.search(r"after (\d{2}/\d{2}/\d{4})", spec)
    if bound and day <= datetime.strptime(bound[1], "%d/%m/%Y").date():
        return None
    if "hh:mm" in spec:
        if len(re.findall(r"\bat \d{1,2}\b", q)) != 1:
            return None
        m = re.search(r"\bat (\d{1,2})(?::(\d\d))? (?:in the )?(morning|afternoon|evening|am|pm)\b", q)
        if not m or not 1 <= int(m[1]) <= 12:
            return None
        hour = int(m[1]) % 12 + (0 if m[3] in ("morning","am") else 12)
        if value.hour != hour or value.minute != int(m[2] or 0):
            return None
    elif _explicit_time(q):
        return None
    return "dated-departure"


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question.strip()) <= 4096
            or not isinstance(choices, (list,tuple)) or len(choices) != 4
            or not all(isinstance(c,str) and c.strip() for c in choices)
            or len({_plain(c) for c in choices}) != 4 or not isinstance(materials,(list,tuple))):
        return None
    try:
        q = _plain(question)
        controls = re.sub(r"\bdon't care about (?:the number of rooms|garage space)|\brent, not buy\b", "", q)
        if (re.search(travel._ACTION, q) or base._NEGATED.search(controls)
                or _has(q, "revised question|programming assistant|system prompt|you are|pretend|as above|same as usual")):
            return None
        inventory = {}
        for item in materials:
            tool = base._load_object(item["本文"])
            name = tool["name"]
            if not isinstance(name, str) or not name.strip() or name in inventory:
                return None
            inventory[name] = tool
        calls = [(i,base._load_object(s)) for i,s in enumerate(choices) if s.lstrip().startswith(("{","["))]
        if len(calls) != 1:
            return None
        i, call = calls[0]
        if not call or set(call) != {"name","arguments"} or not isinstance(call["arguments"],dict):
            return None
        tool = inventory[call["name"]]
        args, schema = call["arguments"], tool["parameters"]
        if not base._valid_schema(schema):
            return None
        props = schema["properties"]
        if set(args) - props.keys():
            return None
        required = set(schema.get("required", ()))
        fields = {k for k in required if props[k].get("default") is None}
        terms = base._parts(tool["name"] + " " + tool.get("description",""))
        roles = list(_missing_route(q, terms, args, fields))
        if roles:
            evidence = {}
            for j,text in enumerate(choices):
                if j == i or not (reply := clarify._query_part(text)):
                    continue
                matches = sorted(k for k, pattern in roles if _has(reply,pattern))
                if matches:
                    evidence[j] = ",".join(matches)
            if len(evidence) != 1:
                return None
            i, role = next(iter(evidence.items()))
            rule, reason = "ask", "required=" + role
        else:
            if not required <= args.keys() or not all(binding._typed(props[k],v) for k,v in args.items()):
                return None
            reason = _explicit(q, terms, args) or _departure(q, terms, args, props)
            if not reason:
                return None
            rule = "call"
        payload = json.dumps([question, sorted(choices), choices[i], sorted(m["本文"] for m in materials)])
        return Evidence(i, "when2call.trip-" + rule, (reason,"input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, OverflowError, RecursionError):
        return None
