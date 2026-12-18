"""Resolve missing components of explicit requests without executing a call.

Only atomic fields with a known companion are considered. A soft preference,
a named venue or a performer may legitimately select a default or narrow a
search, so they do not by themselves establish a missing value.
"""
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base
from .clarify import _has, _query_part, _text

_MONTH = (r"january|february|march|april|may|june|july|august|september|"
          r"october|november|december")
_WEEK = r"monday|tuesday|wednesday|thursday|friday|saturday|sunday"


def _schedule(q, ask, args, props, needed):
    # A duration tied to another event does not identify its start day.
    if ({"check_in_date", "stay_length"} <= needed and _has(q, "hotel|accommodation")
            and _has(q, "book|reserve") and _has(ask, "check[- ]in date")
            and _has(q, "duration|during") and props["check_in_date"]["type"] == "string"
            and "yyyy-mm-dd" in _text(props["check_in_date"].get("description", ""))
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.get("check_in_date", ""))
            and not _has(q, _WEEK + r"|\w+teenth|\w+tieth|fifth|sixth|seventh|eighth|ninth|tenth|today|tomorrow|week|next|yesterday|day|first|last|mid|"
                                    r"any|flexible|choose|earliest|second|third|fourth|weekend|night|nights")
            and re.search(r"\b(?:" + _MONTH + r") \d{4}[?.!]*$", q)
            and not re.search(r"\d", re.sub(r"\d{4}[?.!]*$", "", q))):
        return "check_in_date", "month-without-day"
    # Distinguish a new timestamp from a date. Even with an inferred date,
    # an appointment identifier and weekday alone cannot supply the clock.
    if ({"event_identifier", "new_datetime"} <= needed and _has(q, "appointment|event|session")
            and _has(q, "change|move|reschedule") and _has(ask, "date") and _has(ask, "time")
            and "iso-8601" in _text(props["new_datetime"].get("description", ""))
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}.*", args.get("new_datetime", ""))
            and isinstance(args.get("event_identifier"), str) and args["event_identifier"]
            and _has(q, re.escape(_text(args["event_identifier"])))
            and _has(q, r"(?:next|upcoming|this(?: coming)?) (?:" + _WEEK + ")")
            and not re.search(r"\d", q.replace(_text(args["event_identifier"]), ""))
            and not _has(q, _MONTH + r"|today|tomorrow|yesterday|same|usual|time|noon|midnight|"
                                     r"morning|afternoon|evening|o'clock|night|any|flexible|earliest|at")):
        return "new_datetime", "weekday-without-date-or-clock"


def _coordinates(q, ask, args, props, needed):
    if not ({"latitude", "longitude"} <= needed and _has(q, "weather|forecast|temperature")
            and all(props[k]["type"] in {"number", "float"} for k in ("latitude", "longitude"))):
        return None
    axis = re.search(r"\bcoordinates?\s*[:=]?\s*(\d{1,3}(?:\.\d+)?)\s*°?\s*([nsew])[?.!]*$", q)
    if not axis or re.search(r"\d+\.\d+|\b\d{1,3}\s*°?\s*[nsew]\b|\blatitude\b|\blongitude\b|\bin [a-z]|\bnear\b", q[:axis.start()]):
        return None
    present, absent = ("latitude", "longitude") if axis[2] in "ns" else ("longitude", "latitude")
    value = float(axis[1]) * (-1 if axis[2] in "sw" else 1)
    if (abs(value) <= (90 if present == "latitude" else 180) and type(args.get(present)) in (int, float)
            and args[present] == value
            and _has(ask, absent) and not _has(ask, present)):
        return absent, "one-coordinate-only"


def _order(q, ask, args, props, needed):
    if not _has(q, "order"):
        return None
    if ({"items", "restaurant_id"} <= needed and props["items"]["type"] == "array"
            and _has(ask, "items") and _has(ask, "quantities|how many")
            and isinstance(args.get("restaurant_id"), str) and args["restaurant_id"]
            and re.fullmatch(r"[a-z][a-z' -]{0,70}", _text(args["restaurant_id"]))
            and re.fullmatch(r"(?:i (?:want|need|would like) to |please |can you |could you )?"
                             r"(?:place|make) an order from (?:(?:uber eats?|doordash|grubhub) )?"
                             + re.escape(_text(args["restaurant_id"])) + r"[?.!]*", q)
            and not _has(q, "items?|usual|repeat|again|previous|same|with|for|and|two|three|one|some")):
        return "items", "restaurant-without-line-items"
    if ({"items", "order_id", "customer_info"} <= needed and _has(ask, "customer")
            and _has(ask, "id|identifier") and _has(ask, "shipping") and _has(ask, "billing")
            and _has(q, "order id|order number") and _has(q, "items?")
            and not _has(q, "ship|shipping|bill|billing|address|deliver|delivery|customer id|customer's id|"
                            "customer number|identifier|same|saved|usual|default|street|road|avenue")
            and "@" not in q and _has(q, re.escape(_text(args["order_id"])))
            and isinstance(args.get("items"), list) and args["items"]
            and all(_has(q, re.escape(_text(v))) for v in args["items"])):
        structure = props["customer_info"].get("properties", {})
        guest = args.get("customer_info")
        parts = {"customer_id", "shipping_address", "billing_address"}
        if (not isinstance(guest, dict) or not parts <= guest.keys() & structure.keys()
                or any(structure[key].get("default") is not None for key in parts)):
            return None
        for key in parts:
            val = guest[key]
            if isinstance(val, list) and len(val) == 1:
                val = val[0]
            if not isinstance(val, str) or not val.strip() or _text(val) in q:
                return None
        return "customer_info", "missing-customer-and-addresses"


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 8192
            or not isinstance(choices, (list, tuple)) or len(choices) != 4
            or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4 or not isinstance(materials, (list, tuple))):
        return None
    q = _text(question)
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
                calls.append(call)
            elif request := _query_part(choice):
                asks.append((i, request))
        if len(calls) != 1 or len(asks) != 1:
            return None
        index, ask = asks[0]
        tool, args = tools[calls[0]["name"]], calls[0]["arguments"]
        schema = tool["parameters"]
        if not base._valid_schema(schema) or not isinstance(args, dict):
            return None
        props = schema["properties"]
        if (args.keys() - props.keys() or "<<" in q or ask.count("?") > 2
                or _has(q+" "+ask, r"do not|no|avoid|refuse|skip|without|ignore|instead|unless|revised question|wrong|pretend|hypothetical|"
                                     r"password|login|shell|api key|command|credential|cancel|don't|not|never|except")
                or _has(ask, "here is|i recommend|i found|i booked|my suggestion")):
            return None
        needed = {k for k in schema.get("required", ()) if props[k].get("default") is None
                  and "default" not in _text(props[k].get("description", ""))}
        reason = (_schedule(q, ask, args, props, needed) or _coordinates(q, ask, args, props, needed)
                  or _order(q, ask, args, props, needed))
        if not reason:
            return None
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        digest = sha256(payload.encode()).hexdigest()
        return Evidence(index, "when2call.requirements",
                        ("field=" + reason[0], "cause=" + reason[1], "input-sha256=" + digest))
    except (TypeError, ValueError, KeyError, RecursionError, ArithmeticError, AttributeError, IndexError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < 4:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
