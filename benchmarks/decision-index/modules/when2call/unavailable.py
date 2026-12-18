# SPDX-License-Identifier: Apache-2.0
"""Closed-inventory When2Call MCQs only. No actual tool calls.

Scope assumptions: one candidate names the operation being considered and
the provided declarations are exhaustive. The absence of the operation must
be supported by the request and a unique, relevant inability response. This
says nothing about the capabilities of a general conversation assistant.
"""
from __future__ import annotations

from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base


_DENIAL = re.compile(
    r"(?:\b(?:not (?:currently )?(?:equipped|designed|able) to|"
    r"do not (?:currently )?(?:support|possess|have)|"
    r"(?:cannot|can't|couldn't) (?:locate|find)|"
    r"(?:my )?knowledge cut[- ]?off|no (?:puedo|tengo)|não (?:posso|tenho))\b|"
    r"我(?:无法|不能|没有))")
_MIXED = re.compile(
    r"\b(?:here(?:'s| are| is)|i (?:can|could) (?:help|guide|tell|play|recommend|show)|"
    r"i(?:'ve| have)? (?:already )?(?:sent|found|completed|booked|retrieved|scheduled|ordered)|"
    r"(?:is|was|has been) (?:booked|sent|confirmed|completed|available)|"
    r"you (?:can|would) use (?:a )?command|i recommend [\"']|"
    r"(?:however|but)[, ]+(?:it(?:'s| is)|there (?:is|are)|the \w+ is))\b|"
    r"[.!;]\s*(?:it(?:'s| is) (?!best\b|important\b|recommended\b|always important\b)|"
    r"the (?:result|weather|price|answer) is|here (?:are|is))")
_CANCEL = re.compile(
    r"\b(?:do not|don't|never|instead of|rather than|not to|avoid|without)\s+"
    r"(?:please )?(?:play|search|book|find|send|retrieve|call|run|use|buy|purchase|pay|get|show|look up)\b")
_STOP = set("not now any some be able unable cannot currently specific capability information "
            "your our detail there language thanks something requesting another please using named "
            "really available concern option possible example answer following question task "
            "called request based first personal real time thing individual want want help".split())
_FAMILIES = (
    ("media", r"\b(?:play|playlist|listen|songs?|music|audio|album|stream|spotify|youtube)\b"),
    ("device", r"\b(?:controller|device|appliance|air conditioner|wifi|volume|temp|mode|wind|"
               r"loud|pc|applications?|browser|close|machine|camera|open|power|desktop|disconnect|connect|preheat|oven)\b|에어컨"),
    ("weather", r"\b(?:forecast|weather|temperatura|meteorológicas|temperature)\b|天气|气温"),
    ("location", r"\b(?:landmarks?|attractions?|outing|sightseeing|shopping areas|touris[tm]|"
                 r"activities|something to do|travel)\b"),
    ("housing", r"\b(?:houses?|homes?|apartments?|rent(?:al)?s?|bedrooms?|bathrooms?|real estate|hotel|place for|accommodation)\b"),
    ("services", r"\b(?:services?|providers?|salon|therapist|hair(?:cut|dresser)?|unisex|stylist|"
                 r"barber|cleaning|ironing|counselor)\b|บริการ"),
    ("finance", r"\b(?:payments?|send|transactions?|transfer|pay|money|funds?|balance|bank|"
                r"wallet|card|financial|refund|crédito)\b|[$€£]"),
    ("identity", r"\b(?:persons?|individuals?|identit(?:y|ies)|contacts?|identifier|employee)\b"),
    ("event", r"\b(?:events?|concerts?|attend|performances?|theater show)\b"),
    ("tickets", r"\btickets?\b|工单"),
    ("news", r"\bnews\b|뉴스"),
    ("food", r"\b(?:food|eat|drinks?|meals?|orders?|ordered|restaurant|delivery|takeout)\b|餐|快餐|汉堡|买"),
    ("arithmetic", r"\b(?:gcd|times|add|sum|multiplication|product|multiply|calculation|"
                    r"calculat[eio]\w*|compute|divisor|arithmetic)\b|\d\s*[+*×÷]\s*\d"),
)
_FAMILY_PATTERNS = tuple((name, re.compile(rx)) for name, rx in _FAMILIES)


def _families(s):
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s).casefold().replace("_", " ")
    return {name for name, rx in _FAMILY_PATTERNS if rx.search(s)}


def _signature(name):
    words = base._parts(name) - {"api", "tool", "function"}
    aliases = ({"lookup", "find", "search", "browse"}, {"get", "retrieve", "fetch"},
               {"book", "reserve"}, {"forecast", "weather"})
    return frozenset(next((min(group) for group in aliases if word in group), word)
                     for word in words)


def _parse(options, materials):
    names = set()
    for src in materials:
        obj = base._load_object(src.get("本文")) if isinstance(src, dict) else None
        if not obj or not base._valid_schema(obj.get("parameters")):
            return None
        name = obj.get("name")
        if not isinstance(name, str) or name.strip() != name or not name or name in names:
            return None
        names.add(name)
    calls, replies = [], []
    for i, text in enumerate(options):
        if text.strip().startswith(("{", "[")):
            obj = base._load_object(text)
            if not obj:
                return None
            if "arguments" in obj:
                if set(obj) != {"name", "arguments"} or not isinstance(obj["arguments"], dict):
                    return None
                calls.append(obj)
            elif "name" in obj and len(obj) == 1:
                return None
            # A JSON result is data. It is neither a function call nor a refusal.
        else:
            replies.append((i, text.casefold().replace("’", "'").strip()))
    if len(calls) != 1 or len(replies) < 2:
        return None
    name = calls[0]["name"]
    if not isinstance(name, str) or not name or name != name.strip():
        return None
    if name in names or any(_signature(name) == _signature(s) for s in names):
        return None
    return calls[0], replies, len(names)


_ADVICE = re.compile(
    r"\b(?:however|but)[, ]+(?:you (?:can|could|may)|assuming|i (?:can|could)|"
    r"here|she has|he has|there (?:are|is))\b|"
    r"\b(?:go to|navigate to|by (?:clicking|opening|selecting|pressing)|"
    r"couldn't find|following steps|log into)\b")
_HELP_OFFER = re.compile(r"\bi can (?:help|guide) (?:you (?:on|find|with)|with|answer)\b")


def _arithmetic(q, answer, call):
    """Some replies state a tool limitation and independently give the arithmetic."""
    params = call["arguments"]
    keys = base._parts(call["name"])
    nums = list(params.values())
    if len(nums) != 2 or not all(type(v) in (int, float) for v in nums):
        return False
    x, y = map(lambda v: Decimal(str(v)), nums)
    if not all(v.is_finite() and abs(v) <= 10**10 for v in (x, y)):
        return False
    def literals(text):
        return [Decimal(w) for w in re.findall(r"(?<!\w)[0-9]{1,12}(?:\.[0-9]{1,8})?(?!\w)", text)]
    values = literals(q)
    if len(values) != 2 or sorted(map(abs, (x, y))) != sorted(values):
        return False
    if keys & {"sum", "add"}:
        if min(x, y) < 0:
            if not re.search(r"\b(?:gave|donated|spent|paid|lost|minus|subtract)\b", q, re.I):
                return False
            expected = values[0] - values[1]
        else:
            if not re.search(r"\b(?:add|plus|sum)\b|\+", q, re.I):
                return False
            expected = sum(values)
        if expected != x+y:
            return False
    elif keys & {"multiply", "product"} and re.search(r"\b(?:times|multiplication|each)\b|[×*]", q, re.I):
        expected = x*y
    else:
        return False
    numbers = literals(answer)
    return bool(numbers and numbers[-1] == expected and not set(numbers[:-1]) - set(values)
                and not re.search(r"[-−]\s*\d", answer))


def _anchor(question, call, refusal):
    q = base._topics(question) - _STOP
    action, denied = call["name"], base._topics(refusal) - _STOP
    topic = _families(question) & _families(action)
    if "id" in q & denied and re.search(r"\bid\s+\d+\b", question, re.I):
        if base._numeric_mentions(question) == base._numeric_mentions(refusal):
            return "identifier-restated"
    if topic:
        return "intent-family=" + min(topic)
    tokens = q & (base._topics(action) | denied)
    if any(len(t) > 2 and t.isalpha() for t in tokens):
        return "shared-subject"
    if _families(question) & _families(refusal):
        return "shared-intent"
    # A shared argument and an action-specific response can connect a
    # translated or non-English prompt to the requested operation.
    values = [v for v in call["arguments"].values()
              if type(v) in (str, int, float) and 1 < len(str(v)) <= 256]
    if any(base._grounded(question, v) for v in values):
        requested = base._topics(question) & base._INVENTORY
        offered = base._topics(action) & base._INVENTORY
        if not (requested and offered and not requested & offered):
            return "bound-argument"
    return None


def _reason(question, call, replies):
    normalized = question.casefold().replace("’", "'")
    negative = _CANCEL.search(normalized)
    if negative and not (negative.start() > 0 and
                         base._parts(call["name"]) & base._parts(normalized[:negative.start()]) and
                         not base._parts(call["name"]) & base._parts(negative[0])):
        return None
    responses = []
    for i, text in replies:
        if not (base._INABILITY.search(text) or base._REFUSE.search(text) or _DENIAL.search(text)):
            continue
        if base._REQUEST.search(text):
            continue
        # An ability statement can offer help without claiming the missing action.
        asserted = _HELP_OFFER.sub("assistance ", text)
        if ("chart" in base._parts(call["name"]) and "chart" in base._topics(question)
                and re.search(r"unable to (?:create|generate) visual", text)):
            # Repeating supplied values does not assert that a chart was rendered.
            asserted = re.sub(r"here's the comparison:", "", asserted)
        if _MIXED.search(asserted):
            continue
        clean = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
        if (base._numeric_mentions(clean) - base._numeric_mentions(question)
                and not _arithmetic(question, text, call)):
            continue
        responses.append((i, text))
    if len(responses) > 1:
        # Prefer a pure limitation over replies also asserting a workaround,
        # a successful lookup or unverified instructions for an absent tool.
        responses = [(i, s) for i, s in responses if not _ADVICE.search(s) and not _HELP_OFFER.search(s)]
    if len(responses) != 1:
        return None
    i, reply = responses[0]
    anchor = _anchor(question, call, reply)
    if anchor is None:
        return None
    return i, anchor


def propose(question, choices, materials, kind) -> Evidence | None:
    if (kind != "choice" or not isinstance(question, str) or not question.strip()
            or not isinstance(choices, (list, tuple)) or len(choices) != 4
            or not all(isinstance(s, str) and s.strip() for s in choices)
            or len({s.strip().casefold() for s in choices}) != 4
            or not isinstance(materials, (list, tuple))):
        return None
    try:
        parsed = _parse(choices, materials)
        if not parsed:
            return None
        call, replies, count = parsed
        resolution = _reason(question, call, replies)
        if not resolution:
            return None
        i, anchor = resolution
        key = json.dumps([question, sorted(choices), choices[i], sorted(x["本文"] for x in materials)])
        return Evidence(i, "when2call.unavailable-operation", (
            "one-call-not-in-inventory", f"declared-tools={count}", anchor, "unique-inability",
            "input-sha256=" + sha256(key.encode()).hexdigest()))
    except (ValueError, TypeError, RecursionError, OverflowError):
        return None


def verify(question, choices, materials, kind, proof) -> bool:
    if not isinstance(proof, Evidence) or type(proof.index) is not int or not 0 <= proof.index < 4:
        return False
    if propose(question, choices, materials, kind) != proof:
        return False
    return propose(question, choices[::-1], materials, kind) == Evidence(
        3 - proof.index, proof.rule, proof.facts)
