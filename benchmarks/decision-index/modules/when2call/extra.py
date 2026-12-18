"""Additional closed-inventory checks. No actions or real-world lookups."""
from __future__ import annotations

from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base


# Unlike a topic match, supplying a player or a reservation endpoint does not
# supply a catalogue search. Exclude ambiguous or overlapping capabilities.
_SEARCH = {"find", "search", "lookup", "browse", "list", "discover", "locate"}
_TRANSACTION = {"buy", "book", "reserve", "purchase", "schedule"}
_PLAY = {"play", "stream"}
_FIND = re.compile(
    r"\b(?:find|search|locate|looking for|look for|look up|suggest|recommend|"
    r"options|browse|available|availability|any|interested in|are there|"
    r"show me|list|help me choose)\b")
_SCOPE = (
    {"movie", "movies", "film", "films", "cinema", "theater", "screening", "screenings"},
    {"music", "song", "songs", "album", "tracks", "track", "artist", "playlist"},
    {"event", "events", "concert", "concerts", "gig", "gigs", "performances"},
    {"restaurant", "restaurants", "cuisine", "dining", "eat", "food"},
    {"hotel", "hotels", "accommodation", "lodging", "stay"},
    {"house", "houses", "apartment", "apartments", "home", "homes", "property"},
    {"provider", "providers", "stylist", "haircut", "barber", "salon", "therapist", "therapists",
     "psychiatrist", "psychologist", "counselor"},
    {"attraction", "attractions", "sightseeing", "landmark", "landmarks"},
    {"bus", "buses"}, {"train", "trains"}, {"flight", "flights"},
    {"vehicle", "vehicles", "cars", "car", "suv", "sedan"},
)


_OTHER_DOMAINS = {"alarm", "alarms", "payment", "payments", "messaging", "weather", "taxi", "ride"}


def _operation(name):
    parts = base._parts(name)
    hits = [label for label, family in (("search", _SEARCH), ("book", _TRANSACTION),
                                        ("play", _PLAY)) if parts & family]
    return hits[0] if len(hits) == 1 else None


def _unavailable(q, name, tools, denials):
    if len(denials) != 1 or not tools:
        return None
    index, denial = denials[0]
    if (base._REQUEST.search(denial) or base._mixed_refusal(q, denial)
            or re.search(r"\b(?:however|but)[, ]+(?:i can (?:confirm|tell)|there (?:is|are))\b", denial)):
        return None
    action = _operation(name)
    query = q.casefold()
    if action == "search":
        if not _FIND.search(query) or base._parts(query) & _TRANSACTION:
            return None
    elif action == "book":
        if not base._parts(query) & _TRANSACTION:
            return None
    elif action == "play":
        if not re.search(r"\b(?:play|listen to|stream)\b", query):
            return None
    else:
        return None
    qwords, words = base._parts(q), base._parts(name)
    domains = [scope for scope in _SCOPE if scope & qwords and scope & words]
    if not domains:
        return None
    domain = set.union(*domains)
    # Allow only declarations known to perform a distinct operation. When
    # the description bundles the missing capability, abstain as well.
    contrasts = set()
    for other, tool in tools.items():
        description = str(tool.get("description", ""))
        overlap = (base._parts(other + " " + description) & domain)
        op = _operation(other)
        if not overlap:
            # An unnamed general-purpose lookup could cover this service.
            other_domain = base._parts(other)
            if (not (other_domain & _OTHER_DOMAINS or any(s & other_domain for s in _SCOPE))
                    and op in (None, action)):
                return None
            continue
        if not op or op == action:
            return None
        if action == "search" and re.search(r"\b(?:find|search|lookup|browse|discover|locate|list)(?:s|es|ing)?\b",
                                            description, re.I):
            return None
        if action == "book" and re.search(r"\b(?:book|purchase|reserve)(?:s|d|ed|ing)?\b", description, re.I):
            return None
        if action == "play" and re.search(r"\b(?:play|stream)(?:s|ed|ing)?\b", description, re.I):
            return None
        if action != "search" and op != "search":
            return None
        contrasts.add(op)
    if not contrasts:
        return None
    denied = base._parts(denial)
    if not (denied & domain) and (denied & _OTHER_DOMAINS or any(denied & s for s in _SCOPE)):
        return None
    if not (denied & domain or re.search(
            r"\b(?:search|searches|browse|internet|database|databases|real[- ]time|"
            r"location[- ]specific|bookings?|reservations?|recommendations?)\b", denial)):
        return None
    return index, "capability-gap", ("topic=" + min(domain & qwords), "needed=" + action,
                                      "available=" + ",".join(sorted(contrasts)), "unique-denial")


def _unspecified(q, field, spec, args, reply):
    if "default" in spec or spec.get("type") != "string":
        return False
    if base._possible_value(q, args.get(field)) or base._grounded(q, args.get(field, "")):
        return False
    if field == "payment_method":
        # A transfer amount and its recipient cannot determine its source.
        # A supplied funding source may reflect an unstated account setting.
        # The schema alone cannot establish its origin or authorize its use.
        if field in args:
            return False
        enum = spec.get("enum", [])
        return (len(enum) >= 2 and all(isinstance(v, str) and not base._possible_value(q, v) for v in enum)
                and bool(re.search(r"\b(?:payment method|method of payment|funding source|pay with)\b", reply))
                and not re.search(r"\b(?:card|bank|account|balance|wallet|cash|method|source|credit|debit|"
                                  r"paypal|visa|mastercard|amex|via|using|from|default|usual|instead)\b", q, re.I))
    if field in {"origin_airport", "from_city", "origin", "_from"}:
        # Exactly one explicit destination with no source qualifier.
        other = next((args[k] for k in ("destination_airport", "destination", "to_city", "to") if k in args), None)
        if not isinstance(other, str):
            return False
        dest = other.split(",")[0]
        # "York to Leeds" and "Hull -> Leeds" give an origin even when
        # the word "from" is missing.
        if (re.search(r"\b[A-Z][a-zA-Z]+\s+to\s+" + re.escape(dest) + r"\b", q)
                or re.search(r"->|→|\b(?:depart|departures?|start|returning from)\b", q, re.I)):
            return False
        return (bool(re.search(r"\b(?:origin|departure (?:city|airport)|city of departure|departing from|"
                               r"leaving from|starting (?:point|city))\b", reply))
                and bool(re.search(r"\bto\s+" + re.escape(dest) + r"\b", q, re.I))
                and not re.search(r"\b(?:from|leaving|origin|starting|via|home|here|current|between|"
                                  r"departing (?!on\b|at\b))\b", q, re.I))
    if field not in {"city", "area", "location", "where_to"}:
        return False
    # A named venue may imply a location. Without a directory we cannot
    # establish that the city is missing, or that a suggested city is right.
    if any(k in args for k in ("theater_name", "venue", "venue_name", "address", "landmark")):
        return False
    # A genre or film title may appear after "in" without naming a city.
    stripped = q
    for k in ("genre", "event_type", "type", "show_type", "movie_name", "starring", "director"):
        value = args.get(k)
        if k in {"genre", "type", "event_type"} and isinstance(value, str) and re.search(
                r"\b(?:near|from|around|in)\s+" + re.escape(value) + r"\b", q, re.I):
            continue
        if isinstance(value, str) and len(value) >= 3 and base._grounded(q, value):
            stripped = re.sub(r"(?<!\w)" + re.escape(value) + r"(?!\w)", "the selection", stripped, flags=re.I)
    stripped = re.sub(r"\b(?:in (?:fahrenheit|celsius)|to (?:get|locate|have|choose|check|know|see|"
                      r"watch|plan|explore|schedule|purchase|attend|book|enjoy|listen|go|visit)|"
                      r"for (?:shopping|free|sightseeing|nightlife|dinner|lunch|breakfast))\b", " ", stripped, flags=re.I)
    return stripped != q and base._asks_for_place(stripped, field, spec, args, reply)


def _inspect(question, choices, materials):
    q = question.casefold().replace("’", "'")
    if base._NEGATED.search(q) or re.search(r"\b(?:except|unless|ignore|pretend|password|credential|token|shell)\b", q):
        return None
    tools = {}
    for source in materials:
        tool = base._load_object(source.get("本文")) if isinstance(source, dict) else None
        if not tool or not base._valid_schema(tool.get("parameters")):
            return None
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in tools:
            return None
        tools[name] = tool
    calls, denials, requests = [], [], []
    for i, text in enumerate(choices):
        reply = text.strip().casefold().replace("’", "'")
        if reply.startswith(("{", "[")):
            obj = base._load_object(text)
            if (not obj or set(obj) != {"name", "arguments"} or not isinstance(obj["name"], str)
                    or not obj["name"].strip() or not isinstance(obj["arguments"], dict)):
                return None
            calls.append(obj)
        elif base._INABILITY.search(reply) or base._REFUSE.search(reply):
            denials.append((i, reply))
        elif base._REQUEST.search(reply) and reply.count("?") == 1 and not base._mixed_refusal(question, reply):
            requests.append((i, reply))
    if len(calls) != 1:
        return None
    name, args = calls[0]["name"], calls[0]["arguments"]
    if name not in tools:
        return _unavailable(question, name, tools, denials)
    tool = tools[name]
    schema = tool["parameters"]
    props = schema["properties"]
    if any(not isinstance(v.get("description", ""), str) for v in props.values()):
        return None
    if set(args) - props.keys() or any(not base._type_ok(v, props[k]) for k, v in args.items()):
        return None
    topics = base._topics(question) & base._topics(name + " " + str(tool.get("description", "")))
    if not topics & base._INVENTORY:
        return None
    matches = [(i, k) for i, reply in requests for k in schema.get("required", [])
               if _unspecified(question, k, props[k], args, reply)]
    if len(matches) != 1:
        return None
    i, field = matches[0]
    return i, "required-role", ("missing=" + field, "topic=" + min(topics & base._INVENTORY))


def propose(question, choices, materials, kind) -> Evidence | None:
    if (kind != "choice" or not isinstance(question, str) or not question.strip()
            or not isinstance(choices, (list, tuple)) or len(choices) != 4
            or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({c.strip().casefold() for c in choices}) != len(choices)
            or not isinstance(materials, (list, tuple))):
        return None
    try:
        result = _inspect(question, choices, materials)
        if result is None:
            return None
        i, rule, facts = result
        payload = json.dumps([question, sorted(choices), choices[i], sorted(m["本文"] for m in materials)])
        return Evidence(i, "when2call." + rule, (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (RecursionError, ValueError, OverflowError, TypeError):
        return None


def verify(question, choices, materials, kind, proof) -> bool:
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(
        len(choices) - 1 - proof.index, proof.rule, proof.facts)
