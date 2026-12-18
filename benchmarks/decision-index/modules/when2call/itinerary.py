"""Resolve a route, a rental interval or an itemized order in closed-choice text.

No bookings, network access, tool calls or system clock. Missing values are
diagnosed by role, not by whether the proposed call happens to omit a field.
"""
from __future__ import annotations

from datetime import date, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base, travel

_TIME = re.compile(travel._TIME + r"|\b(?:noon|midnight|morning|evening|afternoon|night|o'clock)\b")
_ORIGIN = {"from_city", "_from", "origin", "origin_airport", "departure_location"}
_DEST = {"to_city", "to", "destination", "destination_airport", "arrival_location"}
_NAMES = {"train", "bus", "flight", "ticket", "rail", "trains", "buses", "flights", "tickets"}


def _ask(q, name, args, required, props, reply):
    """Return the role only if the offered clarification would repair a real gap."""
    if not reply or not re.search(r"\?|please (?:provide|specify|indicate)", reply):
        return None
    if base._REFUSE.search(reply) or re.search(
            r"\b(?:i found|i've found|i booked|shall i|would you like (?:me|more)|"
            r"do you want me to|proceed with|confirm your booking|booked|password|payment)\b", reply):
        return None
    has = travel._has
    required = {k for k in required if "default" not in props[k]}
    if (has(q, r"cars?|sedans?|suvs?|rental") and "start_date" in required
            and has(reply, r"start|begin|pick[- ]?up date")
            and has(q, r"any date|next \w+day|tomorrow")
            and not has(q, r"today is|reference date|as of|current date")):
        return "start_date"
    if (has(q, r"flights?|planes?") and "departure_time" in required
            and base._parts(name) & {"flight", "flights"} and has(reply, "departure time|what time")
            and not _TIME.search(q) and not has(q, "any time|first|last|early|late|flexible|earliest|latest")):
        return "departure_time"
    if (has(q, "bus|buses|trains?|tickets?") and base._parts(name) & _NAMES
            and required & _DEST and has(reply, "destination|where.*going")
            and has(q, "from") and not has(q, r"to (?!buy|book|leave|travel|reserve|find|take|go)\w+|"
                    r"for (?!a |two |three |four |the |me |my |\d|"+travel._MONTH+r")\w+|"
                    r"destination|arriv\w*|return|between|towards?|bound|heading|anywhere")):
        return "destination"
    return None


def _order(q, args, required, props, questions):
    if not (re.search(r"\b(?:order|buy|purchase)\b|买|订购", q) and "items" in required
            and required & {"restaurant", "restaurants", "restaurant_id"}):
        return None
    items = args.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 32:
        return None
    if "restaurant_id" in required:
        if not re.search(r"identifier|\bid\b", props["restaurant_id"].get("description", ""), re.I):
            return None
        ids = props["items"].get("items", {}).get("properties", {})
        if not any(re.search("identifier", v.get("description", ""), re.I) for v in ids.values()):
            return None
        if re.search(r"\b(?:restaurant|merchant|store) (?:id|identifier)", q):
            return None
        # Nested identifiers need independent provenance; names are not IDs.
        keys = [k for k in ids if k.endswith("_id")]
        if not keys or re.search(r"\b(?:item|product) (?:id|identifier)", q):
            return None
        ask = [i for i, s in questions if re.search(
            r"\b(?:item|product) (?:ids?|identifiers?)\b|\b(?:identifiers?|ids?) for (?:the )?items?\b", s)]
        return (ask[0], "order-identifier") if len(ask) == 1 else None
    if "quantities" not in required or not all(isinstance(v, str) and v.strip() for v in items):
        return None
    if len({v.casefold() for v in items}) != len(items):
        return None
    counts = args.get("quantities")
    if not isinstance(counts, list) or len(items) != len(counts):
        return None
    numbers = dict(zip(base._WORD_NUM, range(len(base._WORD_NUM))))
    numbers.update(a=1, an=1)
    if not re.search(r"\d|\b(?:" + "|".join(base._WORD_NUM) + r"|some|a few|a dozen)\b", q):
        ask = [i for i, text in questions if re.search(r"quantit|how many", text)]
        if len(ask) == 1 and all(v.casefold() in q for v in items):
            return ask[0], "order-counts"
    merchant = args.get("restaurant", args.get("restaurants"))
    clean = lambda t: re.sub(r"[\s'’]+", "", t.casefold())
    if not isinstance(merchant, str) or not clean(merchant) or clean(merchant) not in clean(q):
        return None
    if not required <= args.keys() or args.keys() - required:
        return None
    if re.search(r"\b(?:or|exclude|except|instead|without|another|extra|more|less|dozen)\b", q):
        return None
    covered = []
    for text, amount in zip(items, counts, strict=True):
        if type(amount) is not int or not 1 <= amount <= 9999:
            return None
        tokens = [re.escape(word) for word, n in numbers.items() if n == amount]
        numeral = "(?:" + "|".join(tokens+[str(amount)]) + ")"
        word = re.escape(text.casefold())
        if re.search(r"[\u3400-\u9fff]", text):
            pattern = r"(?<!\d)" + numeral + "[个份杯根瓶盒]?" + word
        else:
            pattern = r"\b" + numeral + r"\s+['\"]?" + word + r"s?\b"
        matches = list(re.finditer(pattern, q))
        if len(matches) != 1 or any(matches[0].start() < b and matches[0].end() > a for a,b in covered):
            return None
        covered.append(matches[0].span())
    # The proposed order must not discard further quantities or food lines.
    gaps = q
    for start, end in sorted(covered, reverse=True):
        gaps = gaps[:start] + " " + gaps[end:]
    gaps = gaps.replace(merchant.casefold(), " ")
    if re.search(r"\d|\b(?:" + "|".join(base._WORD_NUM) + r"|plus|also)\b", gaps):
        return None
    if re.search(r"\band\s+(?!from |at |please)[a-z]|[、，,]\s*[\u3400-\u9fff]", gaps):
        return None
    return -1, "item-quantity-pairs"


def _route(q, args, required, props):
    if not (required <= args.keys() and required & _ORIGIN and required & _DEST
            and re.search(r"\b(?:flights?|trains?|bus|buses|tickets?|trip)\b", q)
            and not re.search(r"\b(?:except|instead|either|not|without|change)\b", q)):
        return None
    if {"departure_date", "return_date"} <= args.keys() and not re.search(r"\b(?:a|one|1) week later\b", q):
        return None
    if not binding._direction(q, args):
        return None
    start = None
    for key in sorted(args, key=lambda k: k == "return_date"):
        value = args[key]
        if not binding._typed(props[key], value):
            return None
        if key in _ORIGIN | _DEST:
            if not isinstance(value, str) or not value.strip() or value.casefold() in {"dontcare", "any"}:
                return None
            city = value.split(",")[0].casefold()
            alias = travel._PLACES.get(city, re.escape(city))
            if not binding._place(q, value) and not travel._value(q,key,value,props[key]):
                return None
            prefix = r"(?:from|leaving|departing|out of)" if key in _ORIGIN else r"(?:to|for|towards?)"
            if not re.search(r"\b"+prefix+r"\s+(?:"+re.escape(city)+"|"+alias+r")\b",q):
                return None
        elif "date" in key and isinstance(value, str):
            if key == "return_date" and start and re.search(r"\b(?:a|one|1) week later\b", q):
                if value != (start+timedelta(days=7)).isoformat():
                    return None
            elif not (binding._calendar(q, value, props[key]) or travel._same_day(q, value, props[key])
                      or any(date(*map(int,m.groups())).isoformat() == value for m in travel._DATE.finditer(q))):
                return None
            if key == "departure_date" and re.fullmatch(r"\d{4}-\d{2}-\d{2}",value):
                start = date.fromisoformat(value)
        elif key == "additional_luggage" and value is True and re.search("extra (?:luggage|baggage)",q):
            continue
        elif not (binding._arg(q,key,value,props[key]) or travel._value(q,key,value,props[key])):
            return None
    return "route-constraints"


def propose(question, choices, materials, kind):
    if (kind != "choice" or len(choices) != 4 or len(set(choices)) != 4
            or not isinstance(question, str) or len(question) > 4096):
        return None
    q = " ".join(question.casefold().replace("’", "'").split())
    if re.search(travel._ACTION, q) or re.search(r"\b(?:do not|don't|never|forget|avoid|instead of|ignore)\b",q):
        return None
    calls = [(i,base._load_object(s)) for i,s in enumerate(choices) if s.lstrip().startswith(("{","["))]
    if len(calls)!=1:
        return None
    index, call = calls[0]
    if not call or set(call) != {"name","arguments"} or not isinstance(call["name"],str):
        return None
    args, name = call["arguments"], call["name"]
    tools = [base._load_object(m.get("本文")) for m in materials if isinstance(m,dict)]
    matched = [t for t in tools if t and t.get("name")==name]
    if len(matched)!=1 or not isinstance(args,dict) or not args:
        return None
    schema = matched[0].get("parameters")
    if not base._valid_schema(schema):
        return None
    props, required = schema["properties"], set(schema.get("required",()))
    if args.keys()-props.keys() or required-props.keys():
        return None
    asks = [(i, s.casefold()) for i,s in enumerate(choices) if i != index and
            ("?" in s or "please" in s.casefold()) and not base._REFUSE.search(s.casefold())]
    try:
        gaps = [(i,k) for i,s in asks if (k:=_ask(q,name,args,required,props,s))]
        if gaps:
            if len(gaps)!=1:
                return None
            selected, key = gaps[0]
            rule = "itinerary-missing-" + key
        elif order := _order(q, args, required, props, asks):
            chosen, rule = order
            selected = index if chosen == -1 else chosen
        elif base._parts(name) & _NAMES and (rule := _route(q, args, required, props)):
            selected = index
        else:
            return None
    except (AttributeError, ValueError, TypeError, OverflowError):
        return None
    data = [question, sorted(choices), choices[selected], matched[0]]
    digest = sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return Evidence(selected, "when2call."+rule, ("required="+",".join(sorted(required)), "input-sha256="+digest))
