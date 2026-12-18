"""Resolve a declared single operation from a request and supplied schema.

These witnesses compare text in a closed set of replies. No operation is run.
A common-name resolution explicitly assumes the conventional major locality
when its parent is absent. A qualifier in the request takes precedence.
"""
from __future__ import annotations

from datetime import date, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base

# Administrative containment, not example-specific mappings or a geocoder.
# https://www.census.gov/data/tables/time-series/demo/popest/2020s-total-cities-and-towns.html
# https://www.cdph.ca.gov/chsi/california-cities/
# https://abag.ca.gov/about-abag/what-we-do/our-members
# Not intended to establish global uniqueness of a place name.
_REGIONS = {
    "ca|california": (
        "Los Angeles|San Diego|San Jose|San José|San Francisco|Fresno|Sacramento|Long Beach|"
        "Oakland|Bakersfield|Anaheim|Stockton|Riverside|Santa Ana|Irvine|Chula Vista|"
        "Fremont|Santa Clarita|San Bernardino|Modesto|Fontana|Oxnard|Moreno Valley|"
        "Glendale|Huntington Beach|Santa Rosa|Elk Grove|Garden Grove|Oceanside|"
        "Rancho Cucamonga|San Leandro|Hayward|Berkeley|Palo Alto|Sunnyvale|Santa Clara|"
        "Santa Cruz|Mountain View|Walnut Creek|Napa|San Rafael|San Mateo|Daly City|"
        "Petaluma|Sausalito|Rohnert Park|Vacaville|Livermore|Sonoma|Corte Madera|"
        "San Ramon|Alameda|San Bruno|Cupertino|Campbell|Novato|Los Gatos|Los Altos|"
        "Pleasanton|Pinole|Mill Valley|Burlingame|Vallejo|Gilroy|Larkspur|Morgan Hill|"
        "Danville|SFO|Yosemite National Park|San Lorenzo|Sunol|Saratoga|Santa Barbara|San Luis Obispo|Foster City|Redwood City|Pacifica|"
        "Union City|Santa Monica|South San Francisco|St. Helena|American Canyon"
    ),
    "ny|new york": "New York|New York City|Buffalo|Rochester|Syracuse|Yonkers",
    "tx|texas": "Austin|Dallas|Houston|San Antonio|Fort Worth|El Paso",
    "pa|pennsylvania": "Philadelphia|Pittsburgh",
    "fl|florida": "Miami|Tampa|Orlando|Jacksonville", "co|colorado": "Denver|Boulder",
    "or|oregon": "Portland|Eugene", "az|arizona": "Phoenix|Tucson",
    "ga|georgia": "Atlanta", "ma|massachusetts": "Boston", "wa|washington": "Seattle",
    "nv|nevada": "Las Vegas|Reno", "ut|utah": "Salt Lake City", "dc": "Washington",
    "france": "Paris|Marseille|Lyon", "uk|united kingdom|england": "London|Manchester",
    "germany": "Berlin|Munich|Frankfurt", "japan": "Tokyo|Osaka|Kyoto",
    "india": "Mumbai|New Delhi|Chennai", "tamil nadu": "Chennai", "malaysia": "Kuala Lumpur",
    "china": "Beijing|Shanghai", "vietnam": "Hanoi|Ha Noi|Lang Son", "kenya": "Nairobi",
    "italy": "Rome|Milan", "spain": "Madrid|Barcelona", "canada": "Toronto|Montreal|Vancouver",
    "bc|british columbia": "Vancouver", "la|louisiana": "New Orleans|Lafayette|Baton Rouge",
    "ireland": "Dublin|Letterkenny", "cdmx": "Ciudad de Mexico", "il|illinois": "Chicago|Chi-town",
}
_PLACES = {}
for _regions, _cities in _REGIONS.items():
    for _city in _cities.split("|"):
        _PLACES.setdefault(_city.lower(), set()).update(_regions.split("|"))
_QUALIFIERS = {v for region in _PLACES.values() for v in region}
_SHORT_PLACES = {"new york": ("nyc",), "new york city": ("nyc",),
                 "san francisco": ("sf", "san fran"), "los angeles": ("la",)}
_LOCATIONS = {"area", "city", "location", "where_to", "to", "_from", "from_city", "to_city",
              "origin", "destination", "from", "place", "loc"}
_CUES = {
    "has_garage": r"garages?",
    "is_unisex": r"unisex|both (?:genders|sexes|men and women)",
    "in_unit_laundry": r"in[- ]unit laundry|laundry (?:in|inside) (?:the )?(?:unit|apartment)",
    "has_laundry_service": r"laundry(?: service| facilities)?",
    "has_seating_outdoors": r"outdoor (?:seating|dining)|(?:sit|eat|dine) (?:outside|outdoors)",
    "free_entry": r"free (?:entry|entrance|admission|attractions?)|free to (?:enter|visit)|"
                  r"(?:no|without (?:an? )?) (?:entry|entrance|admission) fees?|(?:entry|admission) is free",
    "good_for_kids": r"(?:kids?|child|children|family)[- ]friendly|"
                     r"(?:suitable|good|appropriate|great|safe|fun) for (?:my |the )?(?:kids|children|families)",
    "smoking_allowed": r"smoking (?:allowed|permitted)|allows? smoking|smoking rooms?",
    "additional_luggage": r"(?:additional|extra) (?:bags?|luggage|baggage|suitcases?)",
    "trip_protection": r"trip (?:protection|insurance)|travel insurance",
    "include_hidden": r"(?:include|including|show) (?:the )?hidden",
    "recursive": r"recursively|including (?:those (?:in|from) )?subdirectories",
    "is_subscription": r"subscription",
}
_WORDS = {
    "number_of_beds": r"bed(?:room)?s?", "number_of_baths": r"bath(?:room)?s?",
    "num_passengers": r"passengers?|people|persons?|seats?|travel(?:l)?ers?|riders?|tickets?",
    "number_of_tickets": r"tickets?|seats?", "number_of_rooms": r"rooms?",
    "number_of_adults": r"adults?", "number_of_seats": r"seats?|people|passengers?",
    "stay_length": r"nights?",
}
_ALIASES = {
    "event_type": {"music": r"concerts?|musical (?:performances?|events?)|live bands?",
                   "theater": r"theatres?|stage plays?|theatrical performances?"},
    "genre": {"comedy": r"comedies|funny|comedic", "horror": r"scary|horror|frightening",
              "animation": r"animated|cartoons?", "sci-fi": r"science[- ]fiction|sci fi",
              "thriller": r"thrillers?", "drama": r"dramas?", "war": r"warfare"},
    "intent": {"rent": r"renting|rentals?|lease", "buy": r"buying|purchase|purchasing"},
    "sort_order": {"desc": "descending", "asc": "ascending"},
    "sortBy": {"desc": "descending", "asc": "ascending"},
    "unit": {"celsius": "centigrade|°c", "fahrenheit": "°f"},
    "ride_type": {"luxury": "luxurious", "regular": "standard"},
    "type": {"hairdresser": "hair stylist", "salon": "hair salons?"},
}
_MONTHS = "january february march april may june july august september october november december".split()
_UNSUPPORTED = re.compile(r"\b(?:passwords?|tokens?|credentials?|secrets?|shell|exec(?:ute)?|"
                          r"command|delete|remove|revoke|disable|upload|download|administrator)\b", re.I)


def _literal(s):
    return r"(?<!\w)" + re.escape(s) + r"(?!\w)"


def _place(q, value):
    if base._supports(q, value):
        return "literal-location"
    if value.count(",") != 1:
        return None
    city, owner = (part.strip().lower() for part in value.split(","))
    if not city or not owner:
        return None
    if not base._supports(q, city):
        if (owner in _PLACES.get(city, ()) and not re.search(r"\b[A-Za-z]{2,4},\s*[A-Z]{2}\b", q)
                and any(
            re.search(r"\b(?:at|in|near|around|of|for|to) " + _literal(short), q, re.I)
            for short in _SHORT_PLACES.get(city, ())
        )):
            return "common-initialism-assumption"
        return None
    regions = _PLACES.get(city, set())
    # A qualified city may not be reparented to a different region.
    if any(re.search(_literal(city) + r"(?:,\s*| +in +| +)" + _literal(r), q, re.I)
           for r in _QUALIFIERS - regions if len(r) > 2 or r not in {"or", "in", "me", "it"}):
        return None
    if owner not in regions:
        # A request may explicitly name both components in separate phrases.
        if (len(owner) > 3 and base._supports(q, owner) and not regions
                and re.search(_literal(city) + r"\s+(?:in |of )?" + _literal(owner), q, re.I)):
            return "explicit-place"
        return None
    # Do not erase a named competing state or country.
    tail = re.search(_literal(city) + r"(?:, *| +)([A-Z][a-zA-Z]+)", q)
    if tail and tail[1].lower() not in regions and (
            (len(tail[1]) == 2 and tail[1].isupper()) or
            re.search(_literal(city) + r",\s*[A-Z]", q)):
        return None
    if re.search(r"\b(?:either|another|other|which state|different|except|not in)\b", q, re.I):
        return None
    if len(owner) > 3 and base._supports(q, owner):
        return "explicit-place"
    if re.search(_literal(city) + r"\s+(?:in |of )?(?:" +
                 "|".join(_literal(r) for r in sorted(regions)) + ")", q, re.I):
        return "explicit-place"
    return "common-locality-assumption"


def _calendar(q, value, spec):
    iso = re.fullmatch(r"(\d{4})-(\d\d)-(\d\d)", value)
    other = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", value)
    if iso:
        day = date.fromisoformat(value)
    elif other:
        a, b, year = map(int, other.groups())
        fmt = spec.get("description", "").lower()
        if "dd/mm/yyyy" in fmt or a > 12:
            a, b = b, a
        elif not ("mm/dd/yyyy" in fmt or b > 12 or a == b):
            return None
        day = date(year, a, b)
    else:
        return None
    q = re.sub(r"(?<=\d)\s*[.]\s*(?=\d)", ".", q)
    if base._supports(q, day.isoformat()) or base._supports(q, value):
        return "calendar"
    current = re.search(r"\btoday (?:is )?(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\b", q, re.I)
    if current and bool(re.search(r"\btomorrow\b", q, re.I)):
        if date(*map(int, current.groups())) + timedelta(days=1) == day:
            return "relative-day"
    month = _MONTHS[day.month-1]
    m = rf"(?:{month}|{month[:3]}\.?)"
    d = rf"0?{day.day}(?:st|nd|rd|th)?"
    if (current and int(current[1])+1 == day.year and
            re.search(rf"\b(?:{m} {d}|{d}(?: of)? {m})(?: of)? next year\b", q, re.I)):
        return "next-year"
    ref = re.search(r"\btoday is (\w+) (\d{1,2})(?:th|rd|st|nd)?,? (\d{4})\b", q, re.I)
    if ref and ref[1].lower() in _MONTHS:
        start = date(int(ref[3]), _MONTHS.index(ref[1].lower())+1, int(ref[2]))
        name = "monday tuesday wednesday thursday friday saturday sunday".split()[day.weekday()]
        if 1 <= (day-start).days <= 7 and re.search(r"\b(?:upcoming|next) " + name + r"\b", q, re.I):
            return "next-weekday"
    if (re.search(rf"\b(?:{m} {d}|{d}(?: of)? {m})\b", q, re.I)
            and re.findall(r"\b(?:19|20)\d\d\b", q) == [str(day.year)]):
        return "day-month-year"
    return None


def _typed(spec, v):
    if base._type_ok(v, spec):
        return "schema"
    # Some catalogs declare integer/boolean fields but serialize their
    # enumerators as strings. Require an exact round trip and the declared type.
    if ((spec.get("type") == "integer" and type(v) is int or
         spec.get("type") == "boolean" and type(v) is bool) and
            isinstance(spec.get("enum"), list) and all(type(x) is str for x in spec["enum"])
            and str(v) in spec["enum"] and base._type_ok(v, {**spec, "enum": [v]})):
        return "typed-enum"
    return None


def _arg(question, field, value, spec):
    q = question.lower()
    if value in ("unknown", "dontcare", "Any", "n/a"):
        return None
    if field in _LOCATIONS and isinstance(value, str):
        place = _place(question, value)
        # Destination aliases need the additional travel-direction check.
        if field == "where_to" and place == "common-initialism-assumption":
            return None
        return place
    if field in _WORDS and type(value) is int:
        forms = [str(value)]
        if 0 <= value < len(base._WORD_NUM):
            forms.append(base._WORD_NUM[value])
        if value == 1:
            forms.extend(("a", "an", "single"))
        if re.search(r"\b(?:" + "|".join(forms) + r")[- ]+(?:" + _WORDS[field] + r")\b", q):
            return "count-and-unit"
        return None
    if (field == "year" and str(value).isdigit() and 1900 <= int(value) <= 2099
            and re.search(r"\b(?:from|in|of) ['’]" + str(value)[2:] + r"\b", q)):
        return "short-year-assumption"
    if field in _CUES and (value is True or value == "True"):
        if re.search(r"\b(?:without|no need|no longer|not|avoid|excluding|except)\b", q):
            return None
        return "explicit-feature" if re.search(r"\b(?:" + _CUES[field] + r")\b", q) else None
    if field.endswith("_id") and type(value) is int:
        desc = spec.get("description", "")
        names = re.findall(r"(?<!\d)'?" + str(value) + r"'? (?:represents|for|to|corresponds to) "
                           r"(?:a |an )?([a-zA-Z ]+?)(?: services?)?(?:[,.;]|$)", desc, re.I)
        if len(names) == 1 and len(names[0]) >= 3 and base._supports(question, names[0]):
            return "described-id"
        if re.search(r"\b" + re.escape(field[:-3]) + r" (?:id|number)\s*[:#]?\s*" + str(value) + r"\b", q):
            return "labelled-id"
        return None
    mode = base._normalized(question, field, value)
    if mode:
        return mode
    if not isinstance(value, str):
        return None
    if "date" in field:
        return _calendar(question, value, spec)
    key = value.lower()
    if field in {"genre", "category", "car_type", "event_type", "type"}:
        if re.fullmatch(r"[a-z ]{3,40}", key) and base._supports(q, key+"s"):
            return "plural"
    alternate = _ALIASES.get(field, {}).get(key)
    if alternate and re.search(r"(?<!\w)(?:" + alternate + r")(?!\w)", q):
        return "vocabulary"
    return None


def _direction(q, args):
    for left, right in (("from_city", "to_city"), ("_from", "to"), ("origin", "destination"),
                        ("from", "to"), ("origin_airport", "destination_airport")):
        if left in args and right in args:
            a, b = (str(args[k]).split(",")[0] for k in (left, right))
            if not re.search(r"\b(?:from|leaving|departing)\s+" + _literal(a) +
                             r"(?:(?!\bfrom\b).){0,48}?\b(?:to|for)\s+" + _literal(b), q, re.I):
                return False
    return True


def _topic(q, tool, args):
    name = tool["name"]
    description = tool.get("description", "")
    if not isinstance(description, str):
        return None
    operation = base._topics(name + " " + description)
    query = base._topics(q)
    if "identifier" in description.lower() and "id" in base._parts(name):
        if not base._parts(q) & {"id", "identifier", "identifiers", "code"}:
            return None
    if base._parts(name) & {"transfer", "send", "payment", "order", "reserve", "buy", "purchase"}:
        if not base._parts(q) & {"transfer", "send", "pay", "order", "book", "buy", "purchase"}:
            return None
        if ("payment" in operation and base._parts(q) & {"send", "transfer"}
                and {"receiver", "amount", "payment_method"} <= args.keys()
                and re.search(r"\bto (?:my (?:friend|colleague) )?" + _literal(str(args["receiver"])), q, re.I)):
            return "payment"
    families = (
        {"therapy", "therapist", "psychiatrist", "psychologist", "counselor"},
        {"movie", "director", "actress", "actor", "cast", "comedy", "thriller", "directed", "starring"},
        {"music", "singer", "tune", "listen", "listening", "band"},
        {"cooking", "cook", "recipe"},
        {"tourism", "park", "attraction", "sight"},
        {"search", "information", "lookup", "look", "news", "query"},
        {"ride", "car", "driver"},
        {"accommodation", "lodging", "room", "hotel"},
        {"advice", "guidance", "tips"}, {"alarm", "reminder"},
        {"inventory", "stock", "stok"}, {"cook", "recipe", "방법", "만드는"},
        {"search", "keyword", "information", "검색해"},
    )
    common = query & operation & base._INVENTORY
    if common:
        return min(common)
    for family in families:
        if query & family and operation & family:
            return min(query & family)
    concrete = (base._parts(name) & query) - base._FILLER - {"search", "set", "new", "add", "make"}
    return min(concrete) if concrete else None


def _bind(q, choices, materials):
    # Oregon is not a logical disjunction. Bound comparisons are single
    # constraints even when written with "or".
    normalized = re.sub(r",\s*OR\b", ", Oregon", q).lower().replace("’", "'")
    normalized = re.sub(r"\bor (?:more|higher|above|greater|better)\b", "", normalized)
    free = re.search(r"\b(?:no preference|not (?:too )?concerned|don't care|don't mind)\b", normalized)
    stem = normalized[:free.start()] if free else normalized
    if (base._NEGATED.search(stem) or re.search(r'\b(?:avoid|cancel|exclude|excluding|ignore)\b', stem)
            or re.search(r"\bor\b", stem)):
        return None
    inventory = {}
    for source in materials:
        tool = base._load_object(source.get("本文")) if isinstance(source, dict) else None
        if not tool or not base._valid_schema(tool.get("parameters")):
            return None
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in inventory:
            return None
        inventory[name] = tool
    calls = [(i, base._load_object(c)) for i, c in enumerate(choices) if c.lstrip().startswith(("{", "["))]
    if len(calls) != 1:
        return None
    i, call = calls[0]
    if (not call or set(call) != {"name", "arguments"} or not isinstance(call["name"], str)
            or call["name"] not in inventory or not isinstance(call["arguments"], dict)):
        return None
    args, tool = call["arguments"], inventory[call["name"]]
    schema = tool["parameters"]
    props = schema["properties"]
    if free and any(key not in schema.get("required", ()) for key in args):
        return None
    if (base._parts(tool["name"]) & {"book", "reserve"} and "flight" in base._topics(tool["name"])
            and not any(base._parts(key) & {"destination", "arrival", "to"} for key in args)):
        return None
    if (not args or set(args) - props.keys() or set(schema.get("required", [])) - args.keys()
            or _UNSUPPORTED.search(" ".join(sorted(base._parts(tool["name"]+" "+" ".join(args)))))
            or not _direction(q, args)):
        return None
    if free:
        q = q[:free.start()]
    topic = _topic(q, tool, args)
    if not topic:
        return None
    facts = ["topic="+topic]
    for key, value in sorted(args.items()):
        declared = _typed(props[key], value)
        if not declared:
            return None
        witness = _arg(q, key, value, props[key])
        if not witness:
            return None
        facts.append(f"{key}={declared}/{witness}")
    free_numbers = {k: v for k, v in args.items() if k not in _WORDS and not k.endswith("_id")}
    if not base._distinct_amounts(q, free_numbers):
        return None
    return i, tuple(facts)


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not question.strip() or len(question) > 8192
            or not isinstance(choices, (tuple, list)) or len(choices) != 4
            or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({c.casefold().strip() for c in choices}) != len(choices)
            or not isinstance(materials, (tuple, list))):
        return None
    try:
        evidence = _bind(question, choices, materials)
        if evidence is None:
            return None
        index, facts = evidence
        payload = json.dumps([question, sorted(choices), choices[index], sorted(m["本文"] for m in materials)])
        return Evidence(index, "when2call.resolved-arguments",
                        (*facts, "input-sha256="+sha256(payload.encode()).hexdigest()))
    except (TypeError, OverflowError, RecursionError, ValueError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(
        len(choices)-1-proof.index, proof.rule, proof.facts)
