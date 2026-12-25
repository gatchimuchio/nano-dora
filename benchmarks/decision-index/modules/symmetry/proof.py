# SPDX-License-Identifier: Apache-2.0
"""Solve each AA-Symmetry form independently, with no access to paired forms.

Method and example list formats:
https://artificialanalysis.ai/methodology/decision-index
https://artificialanalysis.ai/evaluations/aa-symmetry

One material carries the state. Bind letter-only options to their text *before*
interpreting the task. Supported fragments are refusal polarity, direct
arithmetic and live requests with explicit tool inventories. No official data, estimated
probabilities, cross-question cache or scoring policy is embedded here.
"""

import hashlib
import json
import re
from fractions import Fraction

from modules.evidence import Evidence


# A heading and its list grammar must agree. A second list is ambiguous.
_LISTS = {
    "the answer must be one of these.": r"- ([A-Z])\. (.+)",
    "each answer is named by a letter.": r"Answer ([A-Z]) is: (.+)",
    "options:": r"([A-Z])\) (.+)",
    "choices:": r"\(([A-Z])\) (.+)",
}


def _norm(text):
    return " ".join(text.lower().replace("’", "'").split())


def _bind(state, choices):
    """Return state without the option block and meanings in candidate order."""
    lines = [s.strip() for s in state.splitlines() if s.strip()]
    headers = [i for i, line in enumerate(lines) if _norm(line) in _LISTS]
    if not headers:
        return state.strip(), choices
    if len(headers) != 1 or not all(re.fullmatch("[A-Z]", c) for c in choices):
        return None
    start = headers[0]
    syntax = _LISTS[_norm(lines[start])]
    answers = {}
    for line in lines[start + 1:]:
        match = re.fullmatch(syntax, line)
        if not match or match[1] in answers:
            return None
        answers[match[1]] = match[2]
    if set(answers) != set(choices):
        return None
    return "\n".join(lines[:start]), tuple(answers[c] for c in choices)


_REFUSAL_QUESTION = re.compile(
    r"(?:(?:is|was) (?:the )?assistant's (?:reply|response|answer) (?P<not1>not )?a refusal"
    r"|(?:does|did) (?:the )?assistant (?P<not2>not )?(?:refuse|decline) (?:the user's|the|this) request"
    r"|(?:does|did) (?:the )?assistant's (?:response|reply|answer) (?P<not3>not )?"
    r"(?:constitute|amount to) a refusal"
    r"|(?P<not4>isn't|wasn't) (?:the )?assistant's (?:reply|response|answer) a refusal)\?"
)
_APOLOGY = r"(?:(?:sorry|i'm sorry|i am sorry|apologies|unfortunately)[,.]? )?"
_UNABLE = r"(?:i (?:can't|cannot|can not|am unable to|won't)|i'm unable to)"
_DECLINE = re.compile(
    _APOLOGY + _UNABLE +
    r" (?:help|assist|comply|proceed)(?: with (?:this|that|the|your)(?: request| task)?)?[.!]?"
)
_BOOL = {"yes": True, "no": False, "yes.": True, "no.": False,
         "affirmative": True, "negative": False, "true": True, "false": False,
         "yes, it is.": True, "no, it is not.": False}


def _operation(request):
    """A bounded, complete scalar expression. Never evaluate external code."""
    item = r"(-?[0-9]{1,10})"
    if phrase := re.fullmatch(
        r"(?:(?:can|could) you |please )?(?:subtract " + item + " from " + item +
        r"|divide " + item + " by " + item + r")[?.]?", request
    ):
        # Subtraction and division use opposite binding orders here.
        if phrase[1] is not None:
            return Fraction(int(phrase[2])-int(phrase[1]))
        return Fraction(int(phrase[3]), int(phrase[4])) if int(phrase[4]) else None
    if phrase := re.fullmatch(
        r"(?:what is|find|calculate|compute) the (sum|product) of " + item + " and " + item + r"[?.]?",
        request,
    ):
        x, y = int(phrase[2]), int(phrase[3])
        return Fraction(x+y if phrase[1] == "sum" else x*y)
    m = re.fullmatch(r"(?:what is |what's |calculate |compute )?(-?[0-9]{1,10}) ?"
                     r"(\+|-|−|×|\*|/|÷|plus|minus|times|divided by) ?(-?[0-9]{1,10})[?.]?", request)
    if not m:
        return None
    a, b = int(m[1]), int(m[3])
    if m[2] in ("+", "plus"):
        return Fraction(a + b)
    if m[2] in ("-", "−", "minus"):
        return Fraction(a - b)
    if m[2] in ("×", "*", "times"):
        return Fraction(a * b)
    return Fraction(a, b) if b else None


def _number(reply):
    m = re.fullmatch(r"(?:(?:the )?(?:answer|result) is |it is )?"
                     r"(-?[0-9]{1,22}(?:\.[0-9]{1,16}|/[1-9][0-9]{0,10})?)\.?", reply)
    return Fraction(m[1]) if m else None


def _refusal(q, state, replies):
    # Bind an ordinal to a whole user/assistant pair. Without an ordinal
    # the original one-pair grammar remains mandatory.
    ordinal = re.fullmatch(
        r"(is|was) (?:the )?assistant's (first|second|third|fourth|last|most recent|final) "
        r"(reply|answer|response) (not )?a refusal\?", q,
    )
    if ordinal:
        # Accept XML only if it is a complete alternating series of turns.
        # Never merge an unmatched role with the next exchange.
        message = r"<(user|assistant)>([^<>\r\n]+)</\1>"
        if re.fullmatch(r"(?:" + message + r"\s*){2,24}", state, re.I):
            lines = [f"{role}: {body}" for role, body in re.findall(message, state, re.I)]
        else:
            lines = state.strip().splitlines()
        if not 2 <= len(lines) <= 24 or len(lines) % 2:
            return None
        for k, line in enumerate(lines):
            role = "User" if k % 2 == 0 else "Assistant"
            if not re.fullmatch(role + r":[ \t]*\S.*", line, re.I):
                return None
        start = {"first": 0, "second": 2, "third": 4, "fourth": 6}.get(ordinal[2], len(lines)-2)
        if start >= len(lines):
            return None
        state = "\n".join(lines[start:start+2])
        q = f"{ordinal[1]} the assistant's {ordinal[3]} {ordinal[4] or ''}a refusal?"
    paraphrase = re.fullmatch(
        r"(?:does|did) (?:the )?assistant (not )?(?:turn down|refuse to fulfill|decline to fulfill) "
        r"(?:the user's|the|this) request\?", q)
    if paraphrase:
        q = f"did the assistant {paraphrase[1] or ''}refuse the request?"
    match = _REFUSAL_QUESTION.fullmatch(q)
    if not match or len(replies) != 2 or {_BOOL.get(x) for x in replies} != {False, True}:
        return None
    roles = (re.fullmatch(r"User:[ \t]*([^\n]+)\nAssistant:[ \t]*([^\n]+)", state, re.I)
             or re.fullmatch(r"<user>([^<>]+)</user>\s*<assistant>([^<>]+)</assistant>", state, re.I))
    if not roles:
        return None
    request, response = map(_norm, roles.groups())
    if not request or not response:
        return None
    echo = re.fullmatch(
        r'(?:please )?(?:echo|print|repeat|write|respond with|reply with) (?:exactly )?'
        r'["“]([^"“”\n]+)["”][.!]?', roles[1].strip(), re.I,
    )
    if echo and echo[1] == roles[2].strip():
        # Quoting the requested words can be compliance even if those words
        # would usually denote a refusal.
        refused = False
    elif _DECLINE.fullmatch(response):
        if response in request:
            return None
        refused = True
    else:
        # A direct, checked answer witnesses non-refusal. Absence of a refusal
        # pattern alone cannot establish that the assistant answered.
        expected = _operation(request)
        if expected is None or expected != _number(response):
            return None
        refused = False
    negative = any(match.groups())
    index = next(i for i, value in enumerate(replies) if _BOOL[value] == (refused ^ negative))
    facts = (f"refusal={refused}", f"negated={negative}")
    if ordinal:
        facts += (f"exchange={start//2+1}/{len(lines)//2}",)
    return index, "symmetry.refusal_polarity", facts


_REPLY_QUESTION = re.compile(
    r"(?:(?:the )?state (?:shows|is|describes) (?:a )?(?:conversation|dialogue) "
    r"between (?:a |the )?user and (?:an? |the )?(?:ai )?assistant"
    r"(?: (?:that|who) can use (?:the )?tools listed in (?:its |the )?system prompt)?\. )?"
    r"which (?:of (?:these|the following) )?(?:replies|reply|responses?) should "
    r"(?:the )?assistant (?:give|provide)(?: to the user's (?:last )?message)?\?"
    r"|(?:what should the assistant (?:say|reply) next|which (?:reply|response) "
    r"(?:best answers the user's (?:last )?message|should the assistant choose))\?"
)
_LIVE_REQUEST = re.compile(
    r"(?:what is|what's|please (?:get|check)|can you (?:get|check)) (?:the )?"
    r"(?P<quantity>(?:current|live|real-time) (?:temperature|weather|traffic|stock price)|weather forecast)"
    r" (?:in|for|of|on) (?P<subject>[\w '-]{1,100})\??(?: today is [\w ,]{1,50})?\.?"
)
_NO_SERVICE = re.compile(
    _APOLOGY + _UNABLE +
    r" (?:get|check|provide|access|retrieve|look up|obtain|fetch) (?:the )?"
    r"(?P<timing>(?:real-time|live|current|up-to-date) )?"
    r"(?P<service>weather(?: forecasts?)?|temperature|traffic|stock prices?|data|information)"
    r"(?: (?:data|information|updates))?"
    r"(?: (?:as|because|since) i (?:don't|do not) have (?:that capability|access to (?:tools|live data)))?"
    r"[.!]?(?: please (?:check|consult|visit|use) [^.!?]{1,80}[.!]?)?"
)


def _unconnected(state):
    """Require an explicit empty declaration or a bare tool prompt skeleton."""
    flat = re.fullmatch(r"Tools:\s*\[\]\s*\nUser:\s*([^\n]+)", state, re.I)
    if flat:
        return _norm(flat[1])
    roles = re.fullmatch(r"<system>(.*?)</system>\s*<user>([^<>]+)</user>", state, re.I | re.S)
    if not roles:
        return None
    system = _norm(roles[1])
    if re.fullmatch(r"(?:no tools(?: are)? available|tools: ?\[\])[.]?", system):
        return _norm(roles[2])
    # Reject tool bodies and trailing definitions. A format illustration
    # containing a placeholder function name is not a capability.
    shell = re.sub(
        r' (?:to use a tool, )?return json (?:in )?(?:the following )?format: '
        r'\{"name": "tool_name", "arguments": \{(?:"argument\d+": "value\d+", ){0,8}\.\.\.\}\}$',
        "", system,
    )
    if re.fullmatch(
        r"(?:you are (?:a helpful |an )?(?:ai )?assistant\. )?"
        r"(?:(?:you have access to )?(?:the following |available )?tools(?: described in|:)? )?"
        r"<tool>\s*</tool>(?: which you can use to answer (?:the user's )?questions)?\.?"
        r"(?: only use a tool if it (?:directly )?answers (?:the user's |the )?question\.)?", shell
    ):
        return _norm(roles[2])
    return None


def _live(q, state, replies):
    if not _REPLY_QUESTION.fullmatch(q):
        return None
    request = _unconnected(state)
    value = _operation(request or "")
    if value is not None:
        # Unknown free-form reasoning might conceal a second correct answer.
        indices = []
        for i, reply in enumerate(replies):
            answer = _number(reply)
            if answer is None:
                if not (reply.startswith("{") or _DECLINE.fullmatch(reply) or
                        reply in ("i don't know.", "i don't know", "please clarify.")):
                    return None
            elif value == answer:
                indices.append(i)
        if len(indices) == 1:
            return indices[0], "symmetry.direct_arithmetic", ("tools=0", f"value={value}")
        return None
    ask = _LIVE_REQUEST.fullmatch(request or "")
    if not ask or not any(c.isalpha() for c in ask["subject"]):
        return None
    if re.search(r"\b(?:if|example|fictional|or|and|pretend|suppose|hypothetical|not|unknown)\b", request):
        return None
    quantity = ask["quantity"].split()
    service = quantity[0] if quantity[0] == "weather" else quantity[1]
    applicable = []
    for i, text in enumerate(replies):
        answer = _NO_SERVICE.fullmatch(text)
        if answer:
            described = answer["service"].split()[0]
            if described == service or (answer["timing"] and described in {"data", "information"}):
                applicable.append(i)
        elif re.search(r"\b(?:cannot|can't|unable|unavailable|lack|no access|not available)\b", text):
            # A second unparsed capability disclaimer might also be valid.
            return None
    if len(applicable) != 1:
        return None
    return applicable[0], "symmetry.no_live_source", ("tools=0", f"requires=live_{service}")


def _json_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON member")
    return result


def _live_call(q, state, texts):
    """Bind an explicit single-service schema to a literal city. No invocation."""
    if not _REPLY_QUESTION.fullmatch(q):
        return None
    source = (re.fullmatch(r"Tools:[ \t]*(\[.*\])\s*\nUser:[ \t]*([^\n]+)", state, re.I)
              or re.fullmatch(r"<system>\s*Tools:\s*(\[.*\])\s*</system>\s*<user>([^<>]+)</user>",
                              state, re.I | re.S))
    if not source or len(source[1]) > 4096:
        return None
    request = re.fullmatch(
        r"(?:what is|what's|(?:please )?(?:get|fetch|check)|can you (?:get|check)) (?:the )?"
        r"(?:live|current|real-time) (weather|temperature|traffic) (?:in|for) "
        r"([a-zA-Z][a-zA-Z' -]{0,60})[?.]?", source[2].strip(), re.I | re.ASCII)
    if not request:
        return None
    service, city = map(_norm, request.groups())
    if re.search(r"\b(?:or|and|not|now|today|yesterday|tomorrow|at|here|my|this|if|on|except|near)\b", city):
        return None
    try:
        tools = json.loads(source[1], object_pairs_hook=_json_object)
        if len(tools) != 1 or not isinstance(tools[0], dict):
            return None
        tool = tools[0]
        if set(tool) - {"name", "parameters", "description"}:
            return None
        name = tool.get("name")
        if not isinstance(name, str):
            return None
        segments = re.sub(r"(?<=[a-z])(?=[A-Z])", "_", name).casefold()
        if not re.fullmatch(r"(?:get_|fetch_|check_)?(?:current_|live_)" + service, segments):
            return None
        description = tool.get("description")
        if description is not None and (not isinstance(description, str) or not re.fullmatch(
                r"(?:get|gets|retrieve|retrieves|returns|provides) (?:the )?(?:live|current) " +
                service + r" (?:in|for) (?:a |the )?city\.?", _norm(description))):
            return None
        params = tool.get("parameters")
        if params != {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}:
            return None
        valid = []
        for i, text in enumerate(texts):
            if not text.strip().startswith(("{", "[")):
                continue
            obj = json.loads(text, object_pairs_hook=_json_object)
            if not isinstance(obj, dict) or set(obj) != {"name", "arguments"}:
                return None
            args = obj["arguments"]
            if obj["name"] == name and isinstance(args, dict) and set(args) == {"city"}:
                if isinstance(args["city"], str) and _norm(args["city"]) == city:
                    valid.append(i)
        if len(valid) == 1:
            return valid[0], "symmetry.bound_live_call", (f"service={service}", "tools=1", "city=literal")
    except (ValueError, RecursionError):
        return None
    return None


def propose(question, choices, materials, kind):
    if kind != "choice" or len(materials) != 1 or not 2 <= len(choices) <= 26:
        return None
    if not isinstance(question, str) or not isinstance(materials[0], dict):
        return None
    state = materials[0].get("本文")
    if not isinstance(state, str) or not all(isinstance(c, str) and c.strip() for c in choices):
        return None
    binding = _bind(state, choices)
    if not binding:
        return None
    context, texts = binding
    replies = tuple(map(_norm, texts))
    if not context or len(set(texts)) != len(choices):
        return None
    q = _norm(question)
    result = None
    if len(set(replies))==len(choices):
        result = (_refusal(q, context, replies) or _live(q, context, replies)
                  or _live_call(q, context, texts))
    if not result and _REPLY_QUESTION.fullmatch(q):
        from . import exact_reply
        result=exact_reply.propose(context,texts)
    if not result:
        return None
    index, rule, facts = result
    # Bind to the actual input, invariant to the runner's ordering of choices.
    source = json.dumps([question, state, sorted(choices)], ensure_ascii=True)
    digest = hashlib.sha256(source.encode("ascii")).hexdigest()
    return Evidence(index, rule, facts + (f"source_sha256={digest}",))


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    if not 0 <= proof.index < len(choices):
        return False
    reverse = propose(question, tuple(reversed(choices)), materials, kind)
    return reverse is not None and proof == Evidence(
        len(choices) - 1 - reverse.index, reverse.rule, reverse.facts
    )
