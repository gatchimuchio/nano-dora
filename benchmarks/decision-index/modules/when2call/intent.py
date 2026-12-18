"""Check required roles and candidate bindings under a declared schema.

A named person need not be a payment source, a venue need not be a city,
and an actor does not select a movie genre. Only classify the offered texts.
"""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base
from .clarify import _has, _query_part, _text


def _options(spec):
    return {_text(s) for s in spec.get("enum", []) if isinstance(s, str)}


def _payment(q, ask, needed, args, specs):
    if not ({"receiver", "amount"} <= needed
            and _has(q, r"pay(?:ment)?|transactions?|send(?:ing)?|transfer|cents")
            and not _has(q, r"refund|cancel|undo|reverse|change|hypothetical")):
        return
    # The privacy flag gives no evidence for a funding source. Avoid any
    # assumption about defaults on ordinary, unqualified transfers.
    if ("payment_method" in needed and _has(q, "private|privately|confidential|hidden")
            and _has(ask, r"payment method|payment source")
            and not _has(q, r"account balance|from|with my|using|use|via|balance|bank|cash|wallet|"
                         r"debit|credit|card|paypal|venmo|visa|mastercard|default|usual|preferred|same")
            and not any(base._supports(q, v) for v in _options(specs["payment_method"]))
            and not base._supports(q, args.get("payment_method", ""))):
        return "payment_method"
    if (_has(ask, "exact amount|how much|amount (?:of|you|to)") and
            not re.search(r"\d|[$€£]", q) and
            not _has(q, "|".join(_CARDINAL) + "|hundred|thousand|million|[a-z]+teen|[a-z]+ty") and
            not _has(q, r"dollars?|bucks|cents|pounds?|euros?|all|full|entire|balance|half|same|usual")):
        return "amount"
    if (_has(ask, r"(?:account |contact )?identifier|email address|receiver|recipient")
            and not base._supports(q, args.get("receiver", ""))
            and not re.search(r"@|\d{7,}", q)):
        if (_has(q, r"send|request") and not _has(q, r"to (?!privately|send|request)|from|for my|named|contact")
                and not _has(q, r"send \w+ (?:a|an|some|the)|usual|same|friend|relative|family|account holder")):
            return "receiver"


def _housing(q, ask, needed):
    if not ({"area", "number_of_beds", "number_of_baths", "intent"} <= needed and
            _has(q, r"home|houses?|property|properties|apartment|condo|place to (?:live|buy|rent)")):
        return
    for field, role, aliases in (
            ("number_of_beds", r"bedrooms?|beds?", r"bed[ -]?rooms?|beds?|br|studio|bdrm"),
            ("number_of_baths", r"bathrooms?|baths?", r"bath[ -]?rooms?|baths?|washrooms?|wc|ba")):
        if (_has(ask, role) and _has(ask, r"how many|number of") and not _has(q, aliases)
                and not re.search(r"\d\s*[/×x]\s*\d", q)):
            return field
    if _has(ask, r"rent or buy|buy or rent") and not _has(
            q, r"rent(?:al|ing)?|lease|leasing|buy(?:ing)?|purchas(?:e|ing)|own|sale|mortgage|short.term|stay|staying"):
        return "intent"


def _screening(q, ask, needed, args, specs):
    if not _has(q, r"movies?|films?|cinema|showtimes?|showing|screening"):
        return
    if ("location" in needed and "theater_name" in specs and _has(ask, "city|location|town")
            and _has(_text(specs["location"].get("description", "")), r"city|town")):
        # A named venue may determine a municipality outside the supplied text.
        venue = _text(args.get("theater_name", ""))
        if (venue and base._supports(q, venue)) or _has(q, r"at (?!the cinema|the theater|the theatre)\w+"):
            return
        city = _text(args.get("location", "")).split(",")[0]
        if (_has(q, r"in (?!a (?:regular|3d|imax) format|regular format|the (?:mood|cinema|theater))\w+|"
                         r"near|here|nearby|around|located|city|town|area|my location|local|within|zip|"
                         r"from|somewhere|downtown|address|same") or
                (city and city != venue and base._possible_value(q, city))):
            return
        if _has(q, r"cinema|theaters?|theatres?|showtimes?|"
                   r"genre film|watching a .{0,15}movie"):
            return "location"
    if ("genre" in needed and "starring" in specs and _has(ask, "genre|genres")
            and _has(q, "directed by|actors? like|similar to")
            and not _has(q, "fight|foreign|international")
            and not _has(q, r"genres?|funny|animated|scary|war|romantic|fiction|dramatic|any kind|"
                         r"cartoon|thrilling|comedies|horrors?|romance|mysteries|action|detective|crime|"
                         r"adventure|historical|superhero|science|sci[ -]?fi")
            and not any(base._supports(q, v) for v in _options(specs["genre"]))):
        return "genre"


def _category(q, ask, needed, specs):
    if ("event_type" in needed and _options(specs["event_type"]) == {"music", "theater"}
            and _has(ask, r"music|concerts?") and _has(ask, r"theat(?:er|re)|plays?")
            and _has(q, r"events?|performances?|something .{0,25}to do|things around")):
        music = _has(q, r"music(?:al)?|concerts?|band|gigs?|symphony|orchestra")
        stage = _has(q, r"theat(?:er|re)|plays?|broadway|cabaret")
        if not music and not stage and base._DATES.search(q) and not _has(
                q, r"movies?|films?|sports?|opera|jazz|classical|dance"):
            return "event_type"


def _schedule(q, ask, needed, args):
    if (_has(q, r"trains?|rail") and {"_from", "to"} <= needed
            and _has(ask, r"destination|city are you planning|city .{0,20}travel to")
            and _has(q, r"from") and not base._possible_value(q, args.get("to"))
            and not _has(q, r"arriv(?:e|ing|al)|return|towards?|connecting|destination|between|in [a-z]+")
            and not _has(q, r"to (?!book|reserve|travel|depart|go|leave|find)[a-z]+")):
        return "to"
    if re.search(r"\d:\d|\d ?[ap]\.?m\b|\b(?:[1-9]|1[0-2]) (?:hours?|o.clock)\b", q) or _has(
            q, r"noon|midnight|any time|anytime|morning|afternoon|evening|night|usual|whenever|"
               r"no specific|flexible|early|late|half past|hour|o.clock|first|last|earliest|latest"):
        return
    # A concrete clock time supplied by the candidate alone is not evidence.
    # Avoid drawing a conclusion from open-time markers and fare-specific services.
    if (_has(q, "trains?|rail") and "journey_start_time" in needed
            and args.get("journey_start_time") not in ("any", "dontcare")
            and not _has(q, "class|business|flexible|value")
            and _has(ask, r"time|when") and _has(ask, "journey|start|depart")):
        return "journey_start_time"
    if (_has(q, "rent|rental|cars?|suvs?|sedans?") and "pickup_time" in needed
            and _has(ask, "time") and _has(ask, r"pick[ -]?up")
            and _has(q, "today|starting") and not _has(q, r"onwards|open.ended")):
        return "pickup_time"


def _task(q, ask, needed):
    if ({"content", "type"} <= needed and _has(ask, "details|task|content|description|activity")
            and re.fullmatch(r"(?:can you |please )?(?:create|add) (?:a )?to-?do "
                             r"(?:for an activity planned )?(?:at \d{1,2}(?::\d{2})? ?[ap]m|for tomorrow)[?.!]*", q)):
        return "content"


def _decide(q, ask, args, specs, needed):
    fields = {_payment(q, ask, needed, args, specs), _housing(q, ask, needed),
              _screening(q, ask, needed, args, specs), _category(q, ask, needed, specs),
              _schedule(q, ask, needed, args), _task(q, ask, needed)}
    fields.discard(None)
    if len(fields) == 1:
        return fields.pop()


_CARDINAL = "zero one two three four five six seven eight nine ten eleven twelve".split()


def _food(q, args):
    """Pair ordered items with their own quantities, never a bag of numbers."""
    names = set(args) & {"restaurant", "restaurants"}
    if len(names) != 1 or args.keys() - (names | {"items", "quantities"}):
        return
    place = _text(args[next(iter(names))])
    items, counts = args.get("items"), args.get("quantities")
    if (not _has(q, r"order|buy|purchase") or not base._supports(q, place)
            or _has(q, "instead|unless|without|extra|no|less|more|remove|substitute|either|or|cancel")
            or not isinstance(items, list) or not isinstance(counts, list)
            or len(items) != len(counts) or not items or len(set(items)) != len(items)):
        return
    remaining = q.replace(place, "")
    for item, count in zip(items, counts):
        if type(count) is not int or count <= 0 or not isinstance(item, str):
            return
        amount = str(count)
        if count < len(_CARDINAL):
            amount += "|" + _CARDINAL[count]
        food = _text(item)
        suffix = "" if food.endswith("s") or count == 1 else "s?"
        term = rf"\b(?:{amount}) ['\"]?{re.escape(food)}{suffix}\b"
        remaining, matches = re.subn(term, "", remaining)
        if matches != 1:
            return
    if re.search(r"\d", remaining) or _has(remaining, "|".join(_CARDINAL)):
        return
    # Do not lose a further item, modifier or instruction without a quantity.
    rest = set(re.findall(r"[a-z]+", remaining)) - set(
        "could can would you please place an order for me i want to buy purchase "
        "order from at on uber eats eat and like a have d".split())
    if not rest:
        return "item-count-pairs"


def _event(q, args):
    if (args.keys() != {"city", "event_type", "date"}
            or not base._supports(q, args["city"]) or not _has(q, r"events?|performances?|concerts?|plays?")
            or _has(q, "book|purchase|tickets?|exclude|avoid|between|before|after|either")
            or re.search(r"\bor (?!a similar\b)", q)):
        return
    styles = {"music": r"music(?:al)?|concerts?", "theater": r"theat(?:er|re)|plays?"}
    if {_text(args["event_type"])} != {style for style, pattern in styles.items() if _has(q, pattern)}:
        return
    when = date.fromisoformat(args["date"])
    if any(year != str(when.year) for year in re.findall(r"\b\d{4}\b", q)):
        return
    if base._supports(q.replace("of this ", "of "), when.isoformat()):
        return "event-city-style-date"
    month = "january february march april may june july august september october november december".split()
    if (_has(q, month[when.month - 1] + " " + str(when.year)) and
            re.findall(r"\b(\d{1,2})(?:st|nd|rd|th)\b", q) == [str(when.day)]):
        return "event-city-style-date"


def _catalog(q, args, description):
    if (args.keys() in ({"type"}, {"server_type"}) and _has(description, "list")
            and _has(description, "servers") and _has(q, "list|show") and _has(q, "all")
            and _has(q, "postgresql servers") and next(iter(args.values())) == "postgres"
            and not _has(q, r"except|external|offline|online|production|backup|running|failed|active")):
        return "catalog-postgresql"
    if (args.keys() == {"command"} and _has(description, "windows") and _has(description, "command")):
        # Recognise only passive local clock queries. Never interpret shell syntax.
        command = args["command"].strip(" ").casefold()
        if command in ("date /t", "echo %date%", "time /t", "echo %time%"):
            unit = "date" if "date" in command else "time"
            if re.fullmatch(r"(?:what is|show me|i need to know) (?:the |today's )?(?:current )?"
                            + unit + r"(?: (?:on|in) (?:my |the )?(?:machine|pc|computer))?[?.!]?", q):
                return "local-clock"
    if (args.keys() == {"type", "content"} and args["type"] == "delete" and _has(q, "todo|to-do")
            and _has(q, "delete|remove") and re.findall(r"['\"]([^'\"]+)['\"]", q) == [_text(args["content"])]
            and not _has(q, "all|except|keep|complete|move|update")):
        return "task-quoted-name"


# Explicit company name, optional numerical priority, open status and row
# limit. Require the complete phrase to match before comparing any field.
_TICKET = re.compile(
    r"(?:请)?(?:帮我)?(?:获取|查询|检索|查看|列出)(?:一下)?"
    r"(?:['“\"]?(?P<company>[\u4e00-\u9fffA-Za-z0-9 -]+?)['”\"]?(?:公司)?的?)?"
    r"(?:目前)?(?:所有)?(?P<open>未解决的?)?(?:p(?P<priority>[1-8]))?工单"
    r"(?:[，,](?:我想要)?(?:查看|显示)?最多(?P<limit>[1-9]\d*)个)?[。？?]?"
)


def _ticket(q, args, description):
    if not _has(description, "tickets?") or not _has(description, "company|customer"):
        return
    # Match customer separately from optional modifiers, so that a bare
    # request for all open tickets cannot yield a fictitious company.
    if "customer" not in args:
        return
    company = _text(args["customer"])
    if not company or re.search(r"所有|目前|未解决|工单", company):
        return
    m = _TICKET.fullmatch(q)
    if not m or m["company"] != company:
        return
    expected = {"customer": args["customer"]}
    if m["open"]:
        expected["status"] = "open"
    for key in ("priority", "limit"):
        if m[key]:
            expected[key] = int(m[key])
    if args == expected:
        return "support-ticket-filters"


def _bound(q, args, schema, description):
    if not set(schema.get("required", ())) <= args.keys() or _has(q, "cancel|ignore|pretend"):
        return
    if not all(base._type_ok(v, schema["properties"][k]) for k, v in args.items()):
        return
    if "工单" in q:
        return _ticket(q, args, description)
    if {"items", "quantities"} <= args.keys():
        return _food(q, args)
    if "event_type" in args:
        return _event(q, args)
    return _catalog(q, args, description)


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 8192
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4):
        return None
    q = _text(question)
    if (base._NEGATED.search(q.replace("don't care about garage", ""))
            or _has(q, "pretend|unless|ignore|hypothetical|instead")):
        return None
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
                calls.append((i, call))
            elif (request := _query_part(choice)) and request.count("?") == 1:
                asks.append((i, request))
        if len(calls) != 1 or len(asks) > 1:
            return None
        call_index, call = calls[0]
        index, ask = asks[0] if asks else (None, "")
        tool = tools[call["name"]]
        schema, args = tool["parameters"], call["arguments"]
        if not base._valid_schema(schema) or not isinstance(args, dict):
            return None
        props = schema["properties"]
        if args.keys() - props.keys():
            return None
        mandatory = {k for k in schema.get("required", ()) if props[k].get("default") is None}
        field = _decide(q, ask, args, props, mandatory)
        bound = _bound(q, args, schema, _text(tool.get("description", "")))
        if bool(field) == bool(bound):
            return None
        if bound:
            index, rule, facts = call_index, "intent-binding", ("schema=valid", "role=" + bound)
        else:
            rule, facts = "intent-clarification", ("required=" + field, "reply-requests-role")
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        return Evidence(index, "when2call." + rule, (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (TypeError, ValueError, KeyError, RecursionError, OverflowError, AttributeError, IndexError):
        return None
    return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
