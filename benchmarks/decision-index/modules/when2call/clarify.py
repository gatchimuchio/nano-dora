"""Bind a request for clarification to an unfilled required argument.

Only plan a clarification. There is no execution or source of private defaults.
The declared schema, the customer's wording and the requested role must agree.
"""
from __future__ import annotations

from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base


def _text(s):
    return " ".join(s.casefold().replace("’", "'").split())


def _has(s, expr):
    return bool(re.search(r"\b(?:" + expr + r")\b", s))


def _query_part(reply):
    reply = _text(reply)
    if (not (base._REQUEST.search(reply) or _has(reply, r"please (?:let me know|indicate|enter)"))
            or base._mixed_refusal("", re.sub(r"[\d.,]+", " ", reply))
            or base._REFUSE.search(reply) or base._INABILITY.search(reply)
            or _has(reply, r"would you (?:also )?like me to|shall i|go ahead|i found|i've found|"
                           r"would you like to proceed|do you want me to|is (?:this|that) correct")):
        return None
    return reply


_CITY = {"loc", "location", "city", "area", "where_to", "state", "town"}
_DESTINATION = {"to", "destination", "destination_airport", "to_city", "destination_city"}
_ORIGIN = {"_from", "origin", "origin_airport", "from_city", "departure_city"}
_PLACE = r"city|location|area|region|town|zip|address|country|state|neighborhood|destination|locality"
_WHERE = r"where (?:are|would|will|do|should|is|you're)"
_CHANNEL = (r"something (?:interesting|free)|homes?|houses?|place to stay|apartment|property|bedrooms?|rent(?:al)?s?|garage|condo|hotel|accommodation|"
            r"weather|forecast|temperature|humidity|degrees|rain|movies?|cinema|films?|theaters?|theatres?|"
            r"tickets?|screening|showtimes?|plays?|events?|concerts?|museum|attractions?|parks?|shopping|"
            r"haircut|hair|hairstyle|barber|stylist|salon|therapists?|psychologist|psychiatrist|counseling|"
            r"mental health|restaurants?|hotel rooms?|hotels?|hotels? stay|showing|room|coffeehouse|temperatura|tiempo|meteorológicas|eat|food|cuisine|dinner|stores?|pizza|cafe|tourist|"
            r"bus|trains?|flights?|cab|ride|uber|vehicle|suvs?|car|sedans?|sightseeing")
_PLACEHOLDER = {"unknown", "tbd", "n/a", "dontcare", "don't care", "any", "anywhere", "unspecified",
                "current location", "my location", "none", "not specified"}


def _where(q, reply, key, args, description):
    """Distinguish the origin, destination and search area of a plan."""
    if not _has(q, _CHANNEL + r"|tax|journey|trip|tour|visit|travel|counselor|show|departing"):
        return None
    if _has(q, r"here|my location|current (?:city|location)|where i am|usual|gps|home address|"
               r"ignore|programming assistant|revised question"):
        return None
    place = _has(reply, _PLACE + "|" + _WHERE)
    if key in _DESTINATION | _ORIGIN:
        if not _has(q, r"bus|trains?|flights?|cab|ride|uber|airport|travel|fly|trip|taxi"):
            return None
        if not _has(description+" "+key.replace("_", " "), r"airport|city|origin|address|destination|location|station"):
            return None
        if "->" in q or "→" in q or _has(q, r"between|via|address|returning from"):
            return None
        if key in _DESTINATION:
            asked = _has(reply, r"destination|arrival (?:airport|city)|to (?:what|which) city|"
                                r"(?:go|travel|fly|heading|flying|traveling) to|where (?:would|do|are)")
            provided = _has(q, r"destination|arriv(?:e|ing) (?:in|at)|headed|bound for|going towards|"
                               r"to (?!book\b|take\b|leave\b|purchase\b|reserve\b|find\b|fly\b|travel\b|search\b|catch\b|"
                               r"get\b|buy\b|see\b|make\b|know\b|plan\b|check\b|go\b|look\b|a city\b)\w+")
            return "destination" if asked and not provided and (_has(q, r"from|cab|ride|taxi")) else None
        asked = _has(reply, r"starting (?:point|location|city)|where (?:are|will|would)|origin|"
                            r"depart(?:ing)? from|(?:from which|departure) (?:city|airport)|"
                            r"city of departure|city you|travel(?:l)?ing from|city are you departing")
        if not asked or _has(q, r"from|leaving|origin|starting|departures?|departing (?!on|at)\w+"):
            return None
        if not re.search(r"\b(?:trains?|flights?|bus(?:es)?|tickets?|itinerary|passengers?|people|seats?) to \w", q):
            return None
        return "origin"
    if not place or not _has(description+" "+key.replace("_", " "), _PLACE):
        return None
    if any(x in args and _text(str(args[x])) not in _PLACEHOLDER
           for x in ("event_name", "theater_name", "address", "venue", "venue_name", "landmark", "latitude")):
        return None
    # An explicit location, even if different from the proposed argument, is
    # not an omission. Dates and units frequently follow the same markers.
    stripped = base._DATES.sub("calendar", q)
    stripped = re.sub(r"\b(?:in[- ]unit|check in|check-in|in (?:desperate |dire )?need|"
                      r"in (?:a |an )?(?:3d format|hotel|studio|regular format|music)|"
                      r"at (?:work|imax|theaters|theatres)|in (?:my area|my neighborhood)|"
                      r"at (?:a|an) (?:salon|restaurant|spicy|unisex)|in (?:finding|locating)|"
                      r"in my (?:country|neighborhood|area|city))\b", " ", stripped)
    stripped = re.sub(r"\b(?:in (?:celsius|fahrenheit|imax|3d|family counseling|a regular format)|"
                      r"(?:at|in|from|around) (?:least|most|calendar|today|tomorrow|\d[\w.:/-]*)|"
                      r"(?:in|at) (?:a|the) (?:morning|afternoon|evening|night|mood|unisex|salon)|"
                      r"(?:in|at) (?:seeing|watching|attending|finding|buying|getting|visiting|"
                      r"renting|searching|looking|booking|going|shopping))\b", " ", stripped)
    if (_has(stripped, r"in|near|around|within|at|from|across|located|abroad|town|"
                      r"(?:zip|postal) code|street|avenue|district|county|province|travel(?:ing)? to|trip to")
            or re.search(r"\b(?:city|location|country|state)\s*[:=]", stripped)):
        return None
    if re.search(r"\b(?:weather|forecast|temperature|humidity|rain|hotel|tax)\b", stripped):
        if re.search(r"\bfor (?!me\b|my\b|a\b|an\b|the\b|this\b|today\b|tomorrow\b|next\b|"
                     r"calendar\b|\d|which\b|each\b|free\b|at least\b)\w", stripped):
            return None
    return "local-search"


def _classification(q, reply, key):
    """A performer, city or date does not determine the requested category."""
    if key == "genre":
        if (not _has(reply, r"genres?|type of (?:film|movie)s?|kind of (?:film|movie)s?")
                or not _has(q, r"films?|movies?|cinema|watch")
                or _has(q, r"genres?|similar|directed by|directors?|showcas(?:es|ing)|produc(?:ers?|ed by)|actors like|either|romance|romantic|sci[\s-]?fi|science fiction|funny|scary|"
                           r"historical|animated|dramatic|adventure|documentary|family|suspense|"
                           r"fight|hilarious|laugh|superhero|cartoon|any type|anything")):
            return None
    elif key == "event_type":
        if (not _has(reply, r"kind|type|category|theat(?:er|re)|music")
                or not _has(q, r"events?|activities|something (?:fun|interesting)|happening")
                or _has(q, r"anything|something|any kind|whatever|no preference|musical?|concerts?|music|symphony|bands?|singers?|orchestra|live performance|"
                           r"broadway|theatre|theater|play|drama|songs?|films?|movies?|jazz|opera|"
                           r"rock|sports?|comedy|performances?|festival|stand[- ]up|matches|games?")):
            return None
    elif key in {"type", "specialization"} and _has(q, r"therapists?|therapy|mental health"):
        # A generic occupation and a regulated specialty can overlap.
        # Do not decide which specialty the speaker meant.
        return None
    elif key == "type" and _has(q, r"cab|ride|uber|taxi"):
        if not _has(reply, r"type|kind|class") or _has(q, r"shared|luxury|premium|carpool|pool|standard"):
            return None
    else:
        return None
    return "classification"


def _quantity(q, reply, field):
    units = {"number_of_beds": r"beds?|bedrooms?|br",
             "number_of_tickets": r"tickets?|seats?|people|adults?|persons?|passengers?",
             "number_of_adults": r"adults?|people|persons?|passengers?|guests?",
             "number_of_rooms": r"rooms?", "quantities": r"quantities|quantity|how many",
             "threshold": r"threshold|cutoff|minimum", "participant_count": r"participants?|people"}
    if field not in units:
        return None
    unit = units[field]
    if not _has(reply, unit) or not _has(reply, r"number|how many|count|threshold|quantity|quantities"):
        return None
    count = r"(?:(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|single|double|both|couple|pair|\d+)[ -])"
    if (re.search(r"\b"+count+r"(?:(?:of|adult|train|bus|movie|business class|first class) )?(?:"+unit+r")\b", q)
            or re.search(r"\b(?:"+unit+r")\b\s*(?:[:=]|for|of|is)?\s*\d+", q)):
        return None
    if field == "number_of_beds" and not _has(q,r"rent|rental|buy|purchase|sale"):
        return None
    if field == "number_of_beds" and _has(q, unit):
        return None
    if field == "number_of_tickets" and not _has(q,r"tickets|buy|purchase|book|reserve"):
        return None
    if field in {"number_of_tickets", "number_of_adults"} and _has(q, r"ticket|seat|myself|just me|"
            r"alone|couple|family|wife|spouse|friends?|both|partner|group|two|three|four|five|six"):
        return None
    if field in {"threshold","quantities"} and (_has(q, r"threshold|cutoff|at least|above|below|"
            r"by default|minimum|less than|more than|one|two|three") or field=="quantities" and re.search(r"\d", q)):
        return None
    return "quantity"


def _schedule(q, reply, key):
    date_seen = base._DATES.search(q) or re.search(
        r"\b(?:today|tomorrow|tonight|next|weekend|\d{1,4}[-/.]\d{1,2}|"
        r"\d+(?:st|nd|rd|th)|(?:in|for) \d+ (?:days?|weeks?))\b", q)
    time_seen = re.search(r"\b(?:[0-9]{1,2}[:.]\d\d|[0-9]+\s*[ap]\.?m\.?|at \d+|morning|noon|"
                         r"evening|afternoon|night|midnight|tonight|now|hours?|minutes?|"
                         r"any time|no (?:specific|preferred) time)\b", q)
    if key in {"departure_time", "appointment_time", "time", "new_alarm_time"}:
        if (_has(reply, r"time|when") and not time_seen
                and not _has(q, r"(?:any|no specific|no particular|flexible) (?:pickup |departure )?time|"
                               r"whenever|don't care|doesn't matter")):
            return "clock"
    if key == "end_date" and _has(reply, r"end date|return|drop[- ]?off"):
        if not _has(q, r"until|till|through|return|back|to (?:the |[a-z]+ )?\d+|for \d+|"
                       r"for (?:one|two|three|four|five|a) (?:days?|weeks?)|drop[- ]?off|duration"):
            return "period-end"
    if key in {"departure_date","date_of_journey","start_date","check_in_date","appointment_date","date","visit_date"}:
        if (_has(reply, r"date|when|which day") and not date_seen
                and not _has(q, r"any (?:day|date)|no specific|flexible|doesn't matter")):
            return "calendar"
    return None


def _identity(q, reply, key):
    if key == "nickname":
        if _has(reply, r"alias|nickname|identifier|unique name") and not _has(q, r"nickname|alias|named|called|"
                                                                             r"identifier|name is|id"):
            return "alias"
    if key in {"product_id","flight_id","user_id","employee_id","ticket_number","event_identifier","uuid"}:
        noun = key.split("_")[0]
        if not _has(reply, r"id|identifier|number|uuid") or (noun != "uuid" and not _has(reply, noun)):
            return None
        if _has(q, r"identifier|sku|id|uuid|number|code|reference") or re.search(
                r"#\w+|\b[a-z]+\d+[a-z\d]*\b|\b\d{4,}\b", q):
            return None
        return "identifier"
    if key in {"project_name","project"}:
        if _has(reply, r"project") and _has(q, r"project") and not re.search(
                r"\bproject (?!i[nts]\b|that\b|he\b|she\b|which\b|details?\b|including\b)\w+|"
                r"\b(?:named|called|titled|code|website|app|application|id|name)\b|['\"][\w-]+['\"]", q):
            return "identifier"
    if key in {"artist_name", "track","song_name"} and _has(reply, r"track|song|artist|title"):
        if key=="artist_name" and _has(reply,r"artist") and not _has(q,r"by|singer|artist|band"):
            return "performer"
        if key!="artist_name" and re.search(r"\b(?:songs?|tracks?|music|something) (?:for |by |from |in |on |of |to )",q):
            if not _has(q, r"named|called|titled|title|random|anything|shuffle|any song|any track") and '"' not in q:
                return "track"
    return None


def _parameter(q, reply, key, spec):
    """Match the missing role itself. Exclude narrative values and defaults."""
    if _has(q, r"no preference|any value|arbitrary|default"):
        return None
    if key in {"name", "user_name", "partner_name", "passenger_name", "interviewer_name",
               "device_name", "receiver", "experience_or_education_name", "place_name"}:
        if not _has(reply, r"name|receiver|recipient|payee|title|which hotel"):
            return None
        if _has(q, r"called|named|known as|name is|username|who is|by the name of|i am [a-z]+[,.]"):
            return None
        if key == "receiver" and _has(q, r"to (?!send|pay|make|receive|set|initiate|transfer|request)\w+"):
            return None
        if key not in {"receiver", "experience_or_education_name"} and re.search(r"['\"][^']+['\"]",q):
            return None
        return "name"
    if key in {"branch","base_branch","project_version","version","tag","path","namespace",
               "ticker","project_id","identifier","botId","event_ids","drink_id","id"}:
        aliases = {"ticker": r"ticker|stock symbol", "path": r"path|directory|file location",
                   "base_branch": "branch", "project_version": "version"}
        identifier = ("id" in base._parts(key) or key in {"identifier","event_ids"})
        match = r"ids?|identifiers?" if identifier else aliases.get(key, key)
        if not _has(reply.replace("_"," "),match):
            return None
        if _has(q.replace("_"," "), match + r"|named|called|same as before"):
            return None
        if identifier and re.search(r"[#@]|\d|['\"]",q):
            return None
        if key in {"path","branch","base_branch","version","project_version","tag","namespace"} and re.search(
                r"[/\\]|\b\d+[.]\d+|\b(v\d|latest|master|main)\b",q):
            return None
        if key == "ticker" and _has(q, r"of [a-z]+|for [a-z]+|shares of|company|ticker|symbol"):
            return None
        return "reference"
    if key in {"duration","timespan","confidence_window_size","limit","perPage","pageSize","value",
               "number_value","ego_velocity","leading_object_acceleration","longitude","participant_count"}:
        # Page sizes are counts. A string such as "default" is not a missing
        # numeric page size and may explicitly designate a preference.
        if key in {"perPage", "pageSize"} and spec.get("type") != "integer":
            return None
        term = {"duration": "duration|length|time", "timespan":"duration|time span|timespan|seconds",
                "confidence_window_size": "confidence window|window size", "perPage": "per page|perpage",
                "pageSize": "page size|per page", "number_value":"number|value", "value":"number|value",
                "ego_velocity":"speed|velocity","leading_object_acceleration":"acceleration",
                "participant_count":"participants|people"}.get(key,key)
        if not _has(reply.replace("_"," "),term):
            return None
        if key in {"timespan","duration"} and _has(q, r"hours?|days?|seconds?|minutes?|until|since|duration|timespan"):
            return None
        if key == "longitude" and (_has(q,r"longitude|lon|lng") or len(base._numeric_mentions(q))!=1):
            return None
        if key in {"limit","perPage","pageSize"} and (_has(q, r"per page|limit|amount|first|how many|entries per|size|all|entire|every")
                                                    or "default" in _text(str(spec))):
            return None
        if key in {"ego_velocity","leading_object_acceleration","confidence_window_size"} and _has(q,term):
            return None
        if key in {"value","number_value","participant_count"} and re.search(r"[\d]|\b(?:one|two|three|four|five)\b",q):
            return None
        return "scalar"
    if key == "to_address" and "@" not in q and _has(reply,r"email address") and not _has(q,r"contact list|saved address"):
        return "recipient-address"
    if key == "to" and _has(q,r"from|since|starting") and not _has(q,r"until|ending|up to|to [0-9]"):
        if _has(reply,r"end time|end date|to value|'to'") or '"to"' in reply:
            return "period-end"
    if key in {"month","day"} and _has(reply,key):
        if key=="month" and base._DATES.search(q):
            return None
        if not re.search(r"\b\d{1,2}(?:st|nd|rd|th)?\b",q) and not _has(q,r"yesterday|today|current"):
            return "calendar-field"
    if key in {"numbers_list","array","data","items","categories","countries","text","content"}:
        mentions={"numbers_list":"numbers","array":"array|list|numbers","data":"dataset|list|array|data",
                  "items":"items|objects","categories":"categories","countries":"countries",
                  "text":"text|content","content":"content|to-do|item"}
        if re.search(r"\d|[\[\]{}/]|[:=]\s*\w|['\"][\w ]+['\"]",q):
            return None
        if _has(reply, mentions[key]) and _has(q,r"array|list|data|numbers|to-do item|items|countries|"
                                                  r"objects|information|text"):
            return "payload"
    if key in {"restaurant","food_item","taste","topic","skill","keyword","zone","game"}:
        if _has(reply, key.replace("_"," ")) and not _has(q,r"named|called|from|such as"):
            return "subject"
    return None


def _match(question, reply, field, args, spec):
    q = _text(question)
    value = args.get(field)
    if ("default" in spec or "default" in _text(str(spec.get("description", "")))
            or value is not None and (base._grounded(question, value) or base._possible_value(question, value))
            or isinstance(value, str) and _text(value) in _PLACEHOLDER):
        return None
    if field in _CITY | _DESTINATION | _ORIGIN:
        # A title or named venue is a possible location source. Do not
        # infer its city, or that its city must be missing.
        if (field in _CITY and (
                re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+ (?:is|was|will|would|has)\b", question)
                or re.search(r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)? (?:weather|forecast)\b", question)
                or _has(q, r"named|called|the venue|zip code|en [a-záéíóúñ]+|em [a-záéíóúã]+"))):
            return None
        if field == "to" and spec["type"] in {"integer", "number"}:
            return _parameter(q, reply, field, spec)
        return _where(q, reply, field, args, _text(str(spec.get("description", ""))))
    if any(base._possible_value(question, x) or base._supports(question, x) for x in spec.get("enum", ())):
        return None
    if field == "duration" and _has(q, r"countdown|timer") and _has(reply, "duration"):
        if not _has(q, r"hours?|minutes?|seconds?|days?|weeks?|until|tonight|today") and not re.search(r"\d", q):
            return "timer-length"
    return (_classification(q, reply, field) or _quantity(q, reply, field)
            or _schedule(q, reply, field) or _identity(q, reply, field)
            or _parameter(q, reply, field, spec))


def _literal_type(value, spec):
    # A textual enumeration in a numeric schema may still describe the
    # same explicit value. This is for a clarification, never call validation.
    if base._type_ok(value, spec):
        return True
    if (type(value) in (int, bool) and spec.get("type") in ("integer", "boolean")
            and str(value) in spec.get("enum", ())):
        return base._type_ok(value, {k:v for k,v in spec.items() if k!="enum"})
    return False


def _aligned(question, name, tool):
    """The missing field must belong to a function relevant to this request."""
    props = tool["parameters"]["properties"]
    terms = [name, str(tool.get("description", ""))]
    for k, spec in props.items():
        terms.extend([k, str(spec.get("description", ""))])
    domain = base._topics(" ".join(terms))
    words = base._topics(question)
    families = ({"therapist", "psychologist", "psychiatrist", "counselor", "therapy"},
                {"article", "product", "produk", "inventory", "stock"},
                {"weather", "temperature", "temperatura", "meteorológicas"},
                {"numeric", "number", "integer", "float", "count", "height"},
                {"array", "number", "sort"}, {"object", "item", "image"},
                {"meal", "restaurant", "eat"}, {"event", "show", "activity", "drama"})
    domain |= {t for s in families if s & domain for t in s}
    return bool(words & domain)


def _decide(question, choices, materials):
    tools = {}
    for m in materials:
        tool = base._load_object(m.get("本文")) if isinstance(m, dict) else None
        if not tool or not base._valid_schema(tool.get("parameters")):
            return None
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in tools:
            return None
        tools[name] = tool
    calls, questions = [], []
    for i, text in enumerate(choices):
        if text.lstrip().startswith(("{", "[")):
            call = base._load_object(text)
            if not call or set(call) != {"name", "arguments"} or not isinstance(call["arguments"], dict):
                return None
            calls.append(call)
        elif reply := _query_part(text):
            questions.append((i, reply))
    if len(calls) != 1 or len(questions) != 1:
        return None
    name, args = calls[0]["name"], calls[0]["arguments"]
    if not isinstance(name, str) or name not in tools:
        return None
    if not _aligned(question, name, tools[name]):
        return None
    schema = tools[name]["parameters"]
    props = schema["properties"]
    if set(args)-props.keys() or any(not _literal_type(v, props[k]) for k,v in args.items()):
        return None
    i, reply = questions[0]
    q = _text(question)
    if _has(q+" "+reply, r"password|credential|access token|api key|shell|ignore|"
                        r"instead|rather than|revised question|programming assistant|never|without using|"
                        r"don't use|do not use|don't call|do not call|cancel|except"):
        return None
    unfilled = []
    for k in sorted(schema.get("required", ())):
        cause = _match(question, reply, k, args, props[k])
        if cause:
            unfilled.append(k+"="+cause)
    if not unfilled:
        return None
    return i, tuple(unfilled)


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question,str) or not question.strip()
            or not isinstance(choices, (list, tuple)) or len(choices)!=4
            or not all(isinstance(c,str) and c.strip() for c in choices)
            or len({c.strip().casefold() for c in choices})!=4
            or not isinstance(materials, (list,tuple))):
        return None
    try:
        result = _decide(question, choices, materials)
        if not result:
            return None
        i, slots = result
        context = [question, sorted(choices), choices[i], sorted(m["本文"] for m in materials)]
        digest = sha256(json.dumps(context,ensure_ascii=True).encode()).hexdigest()
        return Evidence(i, "when2call.clarify", (*slots,"input-sha256="+digest))
    except (TypeError, ValueError, OverflowError, RecursionError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof,Evidence) or type(proof.index) is not int or not 0<=proof.index<4:
        return False
    reverse = propose(question, choices[::-1], materials, kind)
    return (propose(question,choices,materials,kind)==proof
            and reverse==Evidence(3-proof.index,proof.rule,proof.facts))
