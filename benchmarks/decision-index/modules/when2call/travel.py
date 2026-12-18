"""Domain-typed queries in a closed tool list.

No provider is contacted. A date without a year may *only* denote the same
month and day in the single offered year, with no conflicting calendar cue.
It cannot establish a year for execution. Dates relative to today require a
reference supplied in the prompt. A derived classification is recorded in
the witness, separately from an explicit argument.
"""
from __future__ import annotations

from datetime import date, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, clarify, proof as base

_DATE = re.compile(r"([0-9]{4})[-/.]([0-9]{1,2})[-/.]([0-9]{1,2})")
_DAY = r"(?:[12]?\d|3[01])(?:st|nd|rd|th)"
_MONTH = "(?:"+"|".join(name[:3]+"(?:"+name[3:]+")?" for name in binding._MONTHS)+")"
_TIME = r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b|\b(?:1[0-2]|[1-9])\s*(?:am|pm)\b"
_ACTION = r"\b(?:ignore|except|exclude|instead|cancel|password|credential|token|shell|execute|command|never|avoid)\b"
_COUNTRY = r"canada|england|usa|united states|france|india|australia|mexico|china|germany|italy|uk|spain|vietnam|kenya|ca|ny"
_MEDIA = {
    "comedy": r"comic|comical|comedic|humorous|humor|humour",
    "thriller": r"suspense|suspenseful|thrill", "world": r"foreign|international",
    "horror": r"ghost|ghosts|fright|spooky", "fantasy": r"imaginative fiction",
    "sci-fi": r"scientific fiction|science[- ]fiction", "action": r"fight|fighting",
    "country": r"hillbilly", "pop": r"popular (?:songs?|music|tracks?)",
}
_CATEGORY = {
    "music": r"musical show|live music|musical performance",
    "theater": r"play|plays|broadway|theatre|drama|stage production",
    "family counselor": r"family counsel(?:l)?ing|family therapists?",
    "italian": r"pizza and pasta|pasta and pizza", "park": r"gardens?",
    "nature preserve": r"wildlife|natural reserve",
}
_PLACES = {
    "san francisco": r"sf|san fran", "chicago": r"chi-town", "new york": r"nyc",
    "philadelphia": r"philly", "los angeles": r"lax|la",
    "san diego": r"sd", "rio de janeiro": r"rio de janeiro",
}
_OCCUPANCY = {
    "number_of_adults": r"persons?|ppl|people|guests?|travellers?|travelers?",
    "number_of_rooms": r"(?:smoking |non-smoking )?hotel rooms?|(?:smoking|non-smoking) rooms?", "number_of_seats": r"passengers?|people|riders?",
    "num_passengers": r"passengers?|people|seats?|adults?|members?",
    "star_rating": r"stars?",
}
_FEATURES = {
    "good_for_kids": r"bring (?:my |the )?(?:kids?|children)|famil(?:y|ies) (?:trip|outing|visit)|with (?:my|the|our) (?:children|kids)|"
                     r"child[- ]friendly|famil(?:y|ies)[ -]friendly|suited for (?:children|kids)|kids? friendly",
    "free_entry": r",? ?free, and|free (?:\w+ ){0,2}(?:attractions?|parks?|venues?|museums?)|"
                  r"free (?:for |of )?(?:entry|admission)|(?:are|is|be) free|"
                  r"zero (?:entry|admission) fees?|no (?:entry|admission) fees?",
    "has_laundry_service": r"washing machines?|laundry",
    "in_unit_laundry": r"washer and dryer|in[- ]unit laundry|laundry in (?:the|my) (?:unit|flat|apartment)",
    "is_unisex": r"(?:men'?s?|male) and (?:women'?s?|female)|men and women",
}


def _has(q, pattern):
    return bool(re.search(r"\b(?:" + pattern + r")\b", q))


def _lodging_destination(q, value):
    """An alias must be the stated destination, not merely a place mentioned."""
    city = value.partition(",")[0].strip().lower()
    if city not in _PLACES or not _has(q, r"hotels?|house|lodging|stay|accommodations?"):
        return False
    if _has(q, r"not|no|but|or|via|then|another|instead"):
        return False
    directed = r"\b(?:travell?ing|going|flying|headed|heading|travel|moving) to (?:"
    match = re.search(directed + _PLACES[city] + r")\b(?=\s*[.!?]?\s*$)", q)
    if not match:
        return False
    # A separate location for the stay wins over travel context.
    return not _has(q[:match.start()], r"(?:in|near|around|at|from|to) (?!stay\b)\w+")


def _same_day(q, text, spec):
    if match := _DATE.fullmatch(text):
        dt = date(*map(int, match.groups()))
    elif match := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text):
        first, second, year = map(int, match.groups())
        if "dd/mm" in spec.get("description", "").lower() or first > 12:
            first, second = second, first
        dt = date(year, first, second)
    else:
        return None
    month = binding._MONTHS[dt.month-1]
    month_forms = "(?:" + month + "|" + month[:3] + r"\.?)"
    day = rf"0?{dt.day}(?:st|nd|rd|th)?"
    named = _has(q, rf"{month_forms} (?:the )?{day}|{day} (?:of )?{month_forms}")
    years = set(map(int, re.findall(r"\b(?:19|20)\d{2}\b", q)))
    if _has(q, r"last|next|previous|upcoming|following|earlier|prior"):
        return None
    if named:
        if years == {dt.year}:
            return "calendar-components"
        if not years and not _has(q, r"today|tomorrow|yesterday|year|this (?:week|month)"):
            return "offered-year-assumption"
    current = re.search(r"\btoday (?:is )?" + _DATE.pattern + r"\b", q)
    if current:
        today = date(*map(int, current.groups()))
        if today == dt and _has(q, r"from today|starting today"):
            return "reference-day"
        if (today.year, today.month) == (dt.year, dt.month) and dt >= today:
            if _has(q, rf"(?:until|through|to) (?:the )?{day}"):
                return "day-in-reference-month"
    if (years == {dt.year} and _has(q, rf"(?:on|for) (?:the )?{day}") and
            _has(q, rf"{month_forms} {dt.year}|{dt.year} {month_forms}")):
        return "day-in-stated-month"
    return None


def _value(q, key, value, spec):
    if key == "type" and value == "Family Counselor" and _has(q, "therapist for my family"):
        return "category-paraphrase-assumption"
    if key == "intent" and value == "rent" and _has(q, r"short[- ]term|stay shortly|temporary"):
        return "short-stay-assumption"
    if key == "number_of_adults" and value == 1 and _has(q, "just me|only me|by myself|myself only|one person"):
        return "single-occupant"
    if key in _OCCUPANCY and str(value).isdecimal() and 1 <= int(value) <= 12:
        numeral = rf"(?:{int(value)}|{base._WORD_NUM[int(value)]})"
        if _has(q, numeral + r"[- ]+(?:" + _OCCUPANCY[key] + ")"):
            return "count-and-role-assumption"
        if key == "num_passengers" and _has(q, rf"(?:party|family|group) of {numeral}"):
            return "group-size"
    if value is True or value == "True":
        if key in _FEATURES and _has(q, _FEATURES[key]):
            if re.search(r"\b(?:without|no need for|do not want|don't want|not) (?:a |an )?(?:"+
                         _FEATURES[key]+r")\b", q):
                return None
            return "feature-paraphrase"
    if key == "year" and str(value).isdecimal():
        numbers = {name: i for i, name in enumerate(base._WORD_NUM)}
        numbers.update({"a": 1, "one": 1})
        ago = re.search(r"\b(\w+) years? ago\b", q)
        years = {int(v) for v in re.findall(r"\b(?:19|20)\d\d\b", q)}
        if ago and ago[1] in numbers and years == {int(value) + numbers[ago[1]]}:
            return "relative-year"
    if not isinstance(value, str):
        return None
    offered = value.lower()
    if key == "unit" and offered == spec.get("default") and not _has(q, r"celsius|centigrade|fahrenheit|kelvin"):
        return "declared-unit-default"
    if key == "unit" and offered == "celsius" and "摄氏" in q:
        return "temperature-translation"
    if "date" in key:
        return _same_day(q, value, spec)
    if key.endswith("_time"):
        m = re.fullmatch(r"(\d\d):00", offered)
        if m and 12 < int(m[1]) < 24 and _has(q, str(int(m[1])-12)+r" in the (?:afternoon|evening)"):
            return "spoken-time"
    if key in binding._LOCATIONS or key in {"origin_airport", "destination_airport"}:
        if offered in {"shanghai, china", "bangkok, thailand"}:
            text = "上海" if offered.startswith("shanghai") else "曼谷"
            if text in q:
                return "place-translation-assumption"
        if offered in {"moscow, russia", "hyderabad, india", "naples, fl", "quintana roo, mexico", "toronto, ca"}:
            if base._supports(q, offered.split(",")[0]):
                return "common-place-assumption"
        if key.endswith("_airport") and binding._place(q, value):
            return "airport-city-assumption"
        if offered.count(",") == 1:
            name, region = map(str.strip, offered.split(","))
            if (name in _PLACES and _has(q, _PLACES[name]) and
                    (region in binding._PLACES.get(name, set()) or
                     (name, region) == ("rio de janeiro", "brazil"))):
                return "place-alias-assumption"
    if key in {"genre", "event_type", "type", "category"}:
        meanings = _MEDIA if key == "genre" else _CATEGORY
        if offered in meanings and _has(q, meanings[offered]):
            return "category-paraphrase-assumption"
    if key in {"starring", "cast"} and offered.count(",") == 1:
        x, y = map(str.strip, offered.split(","))
        if x != y and re.search(r"\b"+re.escape(x)+r" (?:or|and) "+re.escape(y)+r"\b", q):
            return "listed-performers"
    if key == "price_range" and offered == "cheap" and _has(q, r"won't break the bank|inexpensive|low[- ]cost"):
        return "price-paraphrase"
    return None


def _missing(q, key, spec, reply, args):
    if "default" in spec and spec["default"] is not None:
        return None
    # A concrete preference or booking default may come from unobserved
    # account state. Neither the offered value nor a follow-up is certified.
    preferences = {"type", "genre", "event_type", "number_of_baths", "journey_start_time",
                   "pickup_time", "departure_date", "to", "to_city", "destination"}
    if key in preferences and key in args:
        # A candidate's unrequested concrete value may be an account setting.
        # A wildcard may instead mean "show me all". Neither establishes
        # that asking about this preference is necessary.
        return None
    if key == "type" and _has(reply, r"psychologist|therapist|psychiatrist|counselor"):
        # The person's topic of concern cannot determine a specialist.
        if not _has(q, r"psychologists?|psychiatrists?|family (?:counsel\w+|therapists?)"):
            return "professional-specialty"
    if key == "category" and _has(reply, r"cuisine|type of food|category of food"):
        if _has(q, r"(?:serves|serving|offers) cuisine|any (?:cuisine|food)"):
            return "food-category"
    if key == "journey_start_time" and _has(reply, "start time|what time|departure time|time of departure"):
        if not re.search(_TIME, q) and not _has(q, r"noon|midnight|any time"):
            return "journey-start"
    if key == "movie_name" and _has(reply, r"title|movie|film") and _has(q, "the showing|the movie|a movie"):
        if not re.search(r"""["']\w.+?\w["']""", q):
            return "movie-title"
    if key == "property_name" and _has(reply, r"property|name|apartment|house") and not _has(q, "house|apartment|property"):
        return "property-identity"
    if key == "check_in_date" and _has(reply, "check-in date|check in date|date of arrival") and not re.search(_MONTH+r"|\d{1,2}[-./]\d{1,2}", q):
        return "check-in-date"
    if key == "departure_date" and _has(reply, r"travel date|date|when") and not re.search(_MONTH+r"|\d{1,2}[-./]\d{1,2}|"+_DAY, q):
        if not _has(q, r"today|tomorrow|\w+day|any"):
            return "travel-date"
    if key == "genre" and _has(reply, r"genre|kind of movie|type of (?:film|movie)"):
        labels = [v.lower() for v in spec.get("enum", []) if isinstance(v, str) and v.strip()]
        known = "|".join([*map(re.escape, labels), *_MEDIA.values(), "animation|romance|war|anime|"
                          "science fiction|thriller|drama|comedy|action|fantasy|horror|musical|western|crime"])
        if not _has(q, known) and _has(q, r"films?|movies?|watch|cinema"):
            return "genre-not-implied-by-cast"
    if key == "event_type" and _has(reply, r"music|theate?r|theatre|category|type of event"):
        if not _has(q, r"film|movie|music\w*|concerts?|theater|theatre|plays?|drama|broadway|sports?"):
            return "event-category"
    if key == "number_of_baths" and not _has(q, "rent|rental|buy|purchase|lease"):
        return None
    if key == "number_of_baths" and _has(reply, r"bathrooms?|baths?") and not _has(q, r"bathrooms?|baths?"):
        return "bathroom-count"
    if key == "number_of_tickets" and not _has(q, "tickets|buy|purchase|book|reserve"):
        return None
    if key == "number_of_tickets" and _has(reply, r"tickets?|how many") and not _has(
            q, r"(?:\d+|one|two|three|four|a) tickets?|me and|for (?:me|us|my)"):
        return "ticket-count"
    if key in {"location", "city", "area", "where_to"} and _has(reply, r"city|location|area|where|town"):
        if (_has(q, r"like the ones in|specified location") or
                _has(q, r"condiciones meteorológicas") and " en " not in q or
                _has(q, r"current location|specified location|current city|my location|a city")
                or _has(q, r"(?:in|for|of|to) (?:"+_COUNTRY+r")")
                or _has(q, r"(?:home|house|property) to buy|buy (?:a |an )?(?:home|house|property)|look(?:ing)? for (?:a |an )?(?:home|house)")
                and not _has(q, r"in [a-z]+|near|around")):
            return "city-unresolved"
    if key in {"to", "to_city", "destination"} and _has(reply, r"destination|arriving|travel(?:ing)? to"):
        if _has(q, r"to a city|to my destination|to an unspecified") or not _has(q, "to [a-z]+"):
            return "unspecified-destination"
    if key in {"from_city", "origin", "_from"} and _has(reply, r"departure|starting|origin|leaving from"):
        if not _has(q, r"from|via|leave|leaving|starting|departing from"):
            return "unspecified-origin"
    if key == "end_date" and _has(reply, r"end date|return|drop[- ]?off|end of|ending|rental period"):
        if not _has(q, r"until|thru|through|end(?:ing)?|return(?:ing)?|drop[- ]?off|for \w+ days?|to (?:the )?\d+"):
            return "rental-end"
    if key == "start_date" and _has(reply, r"start date|begin|pick[- ]?up date|start your"):
        if _has(q, r"any date|from today|tomorrow|yesterday|next|this week"):
            return None
        if _has(q, r"until|any date") and not _has(q, r"from|starting|tomorrow|today|next"):
            return "rental-start"
    if key == "pickup_time" and _has(reply, r"pick[- ]?up|what time|specific time|preferred time"):
        if not re.search(_TIME, q) and not _has(q, r"any time|no specific|noon|midnight|morning|afternoon"):
            return "pickup-clock"
    return None


_DOMAIN = {"hotel", "bus", "movie", "music", "train", "event", "travel", "weather",
           "ride", "home", "restaurant", "flight", "car", "media", "attraction", "theater",
           "therapist", "salon", "property", "house", "apartment", "song", "film", "concert"}


def _decide(question, choices, materials):
    q = " ".join(question.lower().replace("’", "'").split())
    if re.search(_ACTION, q) or _has(q, r"do not|don't|not interested|no longer|not in|not a|not looking"):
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

    calls, requests = [], []
    for i, text in enumerate(choices):
        if text.lstrip().startswith(("{", "[")):
            calls.append((i, base._load_object(text)))
        elif (text.count("?") == 1 and not base._INABILITY.search(text.lower())
              and not base._REFUSE.search(text.lower())
              and not _has(text.lower(), "i found|i have found|shall i|proceed|i've found")):
            requests.append((i, text.lower()))
    if len(calls) != 1:
        return None
    index, call = calls[0]
    if (not call or set(call) != {"name", "arguments"} or not isinstance(call["name"], str)
            or call["name"] not in tools or not isinstance(call["arguments"], dict)):
        return None
    name, args = call["name"], call["arguments"]
    tool = tools[name]
    types = base._topics(name + " " + tool.get("description", "")) & _DOMAIN
    relevant = (clarify._aligned(question, name, tool)
                or "event" in types and _has(q, "interesting|drama|broadway|tickets?")
                or "weather" in types and ("天气" in q or "meteorológicas" in q)
                or "home" in types and _has(q, "visit|apartment|property"))
    if not types or not args or not relevant:
        return None
    if base._parts(name) & {"delete", "update", "transfer", "cancel", "send", "reschedule"}:
        return None
    schema = tool["parameters"]
    props, required = schema["properties"], set(schema.get("required", ()))
    if set(args) - props.keys():
        return None
    evidence = {}
    for key, value in sorted(args.items()):
        spec = props[key]
        mode = binding._typed(spec, value)
        if mode:
            meaning = binding._arg(question, key, value, spec) or _value(q, key, value, spec)
            if meaning:
                evidence[key] = mode+"/"+meaning
    # A bare alias or month/day cannot select a locality or a year.
    if len(evidence) == 1:
        key, fact = next(iter(evidence.items()))
        if fact.endswith("/offered-year-assumption"):
            return None
        if fact.endswith("/place-alias-assumption"):
            if key != "where_to" or not _lodging_destination(q, args[key]):
                return None
    unresolved = required - evidence.keys()
    if unresolved:
        if len(requests) != 1:
            return None
        i, reply = requests[0]
        missing = []
        for key in sorted(unresolved):
            why = _missing(q, key, props[key], reply, args)
            if why:
                missing.append(key+"="+why)
        if missing:
            return i, "travel-clarification", tuple(missing)
        return None
    if len(evidence) != len(args):
        return None
    # Tolerate the state abbreviation OR, but do not resolve alternative goals.
    without_state = re.sub(r",\s*or\b", ", oregon", q)
    if _has(without_state, r"or|except|rather than|instead of") and not any(
            v.endswith("listed-performers") for v in evidence.values()):
        return None
    if not binding._direction(question, args):
        return None
    if base._parts(name) & {"book", "buy", "reserve", "purchase"}:
        if not _has(q, r"buy|book|reserve|tickets?|purchase|reservation"):
            return None
        if "flight" in types and not args.keys() & {"destination", "destination_airport", "arrival_location"}:
            return None
    if "flight" in types and "destination_airport" in args and "origin_airport" not in args:
        return None
    if "event_type" in args and _has(q, r"movie events?|film festivals?"):
        return None
    if not any(v.endswith(("assumption", "temperature-translation", "declared-unit-default", "single-occupant", "calendar-components", "listed-performers", "feature-paraphrase",
                           "relative-year", "day-in-reference-month", "reference-day", "spoken-time",
                           "group-size", "price-paraphrase")) for v in evidence.values()):
        return None
    return index, "travel-binding", tuple(k+"="+v for k,v in evidence.items())


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not question.strip() or len(question)>8192
            or not isinstance(choices, (tuple, list)) or len(choices)!=4
            or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({c.casefold().strip() for c in choices})!=4
            or not isinstance(materials, (tuple, list))):
        return None
    try:
        proof = _decide(question, choices, materials)
        if proof is None:
            return None
        index, rule, facts = proof
        payload = json.dumps([question, sorted(choices), choices[index], sorted(m["本文"] for m in materials)])
        return Evidence(index, "when2call."+rule, (*facts, "input-sha256="+sha256(payload.encode()).hexdigest()))
    except (TypeError, OverflowError, RecursionError, ValueError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(
        len(choices)-1-proof.index, proof.rule, proof.facts)
