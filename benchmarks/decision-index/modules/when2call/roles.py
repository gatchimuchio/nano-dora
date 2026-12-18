"""Local text evidence for option sets containing one proposed operation.

A value in a proposed operation must be bound to its role, including the
direction of a translation, an explicit visibility instruction on a payment
or the membership of each item in a partition. No requests are executed.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base, services, venue
from .clarify import _has, _query_part, _text

# Each pair constrains both the declared responsibility and the user's text.
# An account link is not an account type. A loan balance is not an income test.
_GROUPS = (
    (r"greeting\w*|hello\w*", r"hello|hi|hey|good (?:morning|afternoon|evening)"),
    (r"link(?:ing)? accounts?", r"(?:link|connect)(?:ing)? (?:my |the )?accounts?"),
    (r"telephone banking", r"tele(?:phone)?[- ]banking"),
    (r"(?:working|bank|opening) hours", r"banks? (?:open|closed)|(?:working|opening) hours"),
    (r"(?:different )?types? of (?:bank )?accounts?", r"(?:savings|special|checking|current) accounts?"),
    (r"automatic withdrawals?", r"(?:automatic|recurring) withdrawals?"),
    (r"income requirements?", r"income|salary|wages"),
    (r"balance checks?|due dates?", r"how much do i owe|outstanding balance|payment due"),
    (r"routing numbers?", r"routing numbers?|account numbers?"),
    (r"activating|activation", r"activat(?:e|ion|ing)"),
    (r"atms?", r"atms?"),
    (r"cancel(?:ling|ing|lation)?", r"cancel(?:ling|ing)? (?:my |a )?(?:bank )?card"),
    (r"rewards?|benefits?", r"rewards?|points"),
    (r"cashier's checks?", r"cashier's checks?"),
    (r"goodbye", r"goodbye|bye"),
)


def _partition(raw, args, props):
    if not args or not _has(raw.lower(), "classify|categorize") or len(args) > 32:
        return
    if not all(isinstance(x, list) and x and all(isinstance(y, str) for y in x) for x in args.values()):
        return
    source = raw.replace("\\n", "\n").splitlines()
    if not source or base._NEGATED.search(_text(source[0])):
        return
    if len(source) < 2:
        return
    if source[1].strip().startswith("["):
        source = json.loads("\n".join(source[1:]))
    else:
        source = [s.strip().removeprefix("- ").strip("'\"") for s in source[1:] if s.strip()]
    if not isinstance(source, list) or not source or not all(isinstance(s, str) and s for s in source):
        return
    if Counter(source) != Counter(item for items in args.values() for item in items):
        return
    # Validate a true partition against every array in the declaration, not
    # just the candidate's supplied keys. Overlapping meanings are ambiguous.
    def matchable(d):
        return {pattern for requirement, pattern in _GROUPS if _has(d, requirement)}
    classes = {k: matchable(_text(p.get("description", ""))) for k, p in props.items()
               if p.get("type") == "array"}
    for k, items in args.items():
        for item in items:
            text = _text(item)
            if base._NEGATED.search(text):
                return
            matches = {key for key, rules in classes.items() if any(_has(text, rule) for rule in rules)}
            if matches != {k}:
                return
    return "topic-partition", f"member-count={len(source)}"


_LANGUAGES = {
    "danish": "da", "english": "en", "spanish": "es", "french": "fr", "german": "de",
    "italian": "it", "chinese": "zh", "japanese": "ja", "korean": "ko", "swedish": "sv",
    "portuguese": "pt", "dutch": "nl", "polish": "pl", "arabic": "ar", "finnish": "fi",
}


def _translation(raw, args):
    if args.keys() != {"input_text", "src_lang", "tgt_lang"}:
        return
    text = args["input_text"]
    # Require an exact quoted payload including capitalization. Only the
    # instruction prefix is normalized. Extra directions are out of scope.
    m = re.fullmatch(r"""([^:'"\n]+):\s*(['"])([^\n]+)\2[?.! ]*""", raw.strip())
    if not m or text != m[3]:
        return
    languages = "|".join(_LANGUAGES)
    pair = re.fullmatch(
        rf"(?:can you |could you |please )?(?:help me )?translate (?:this |the )?(?:text from |from )?"
        rf"({languages})(?: text| phrase| sentence)? (?:to|into) ({languages})", _text(m[1]))
    if (pair and pair[1] != pair[2] and args["src_lang"] == _LANGUAGES[pair[1]]
            and args["tgt_lang"] == _LANGUAGES[pair[2]]):
        return "language-direction", "quoted-input"


def _catalog(q, args, props, topic):
    if args.keys() == {"project_name"} and "project" in topic:
        # Accept a partial title only under a declared, finite project list.
        m = re.fullmatch(r"(?:how about|describe|details (?:of|for)|what about) (?:the )?([\w -]+?) project[?.!]*", q)
        if not m:
            return
        token = _text(m[1]).replace("-", " ")
        if len(token) < 3:
            return
        candidates = [v for v in props["project_name"].get("enum", []) if isinstance(v, str)
                      and _has(_text(v).replace("-", " "), re.escape(token))]
        if candidates == [args["project_name"]]:
            return "project-catalog", "unique-title-fragment"
    if (args.keys() == {"interviewer_name", "include_comments"} and "interviewer" in topic
            and _has(q, "ratings?|reviews?") and _has(q, "interviewer") and
            not _has(q, "no|except|exclude|without|compare|omit|cancel|delete")):
        person = re.escape(_text(args["interviewer_name"]))
        if (args["include_comments"] is True and _has(q, r"comments?")
                and _has(q, rf"for {person} interviewer|interviewer (?:named )?{person}[?.!]*$")):
            return "named-reviews", "comments-requested"
    if args.keys() == {"default_date"} and "date" in topic and _has(q, "select|choose|pick"):
        fmt = _text(props["default_date"].get("description", ""))
        m = re.fullmatch(r"(\d\d)-(\d\d)-(\d{4})", args["default_date"])
        if m and "dd-mm-yyyy" in fmt and not _has(q, r"after|before|earlier|later|between|until|from"):
            day = date(int(m[3]), int(m[2]), int(m[1]))
            if base._supports(q, day.isoformat()) and len(re.findall(r"\b\d{4}\b", q)) == 1:
                return "calendar-day", "declared-day-month-year"
    if (args.keys() == {"province_id", "service_ids"} and "service" in topic
            and _has(q, r"providers?|services?") and not _has(q, r"rating|star|available|age|date|district")
            and isinstance(args["service_ids"], list) and len(args["service_ids"]) == 1):
        province = services._bind(q, "province_id", props["province_id"], args["province_id"])
        service = services._bind(q, "service_id", props["service_ids"], args["service_ids"][0])
        if province and service:
            return "catalog-services", "separate-service-and-province-tables"


# Interpret one monetary amount in major currency units. Avoid silently
# filling funding sources, recipients, privacy and amounts on missing input.
_SMALL = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_VALUES = {word: i for i, word in enumerate(_SMALL)}
for i, word in enumerate(_TENS, 2):
    _VALUES[word] = i * 10
    _VALUES.update({word + " " + u: i * 10 + j for j, u in enumerate(_SMALL[1:10], 1)})
_NUMBER = re.compile(r"\b(" + "|".join(map(re.escape, _VALUES)) + r") (?:dollars?|bucks?)\b")


def _payment(q, args, props):
    if (not {"receiver", "amount", "payment_method"} <= args.keys()
            or args.keys() - {"receiver", "amount", "payment_method", "private_visibility"}
            or not _has(q, "send|pay|payment|transaction|transfer")
            or _has(q, r"refund|cancel|undo|split|each|more|less|instead|request|reverse|recurring|"
                       r"cad|aud|cents?|pounds?|euros?|thousand|hundred|million|half|minus|negative|plus")
            or _has(_text(props["amount"].get("description", "")), "cents|smallest|minor")):
        return
    receiver = re.escape(_text(args["receiver"]))
    method = _text(args["payment_method"])
    if not receiver or not _has(q, "(?:to|with) " + receiver) or _has(q, "both|shared|divide|and then"):
        return
    if re.search(r"\b(?:to|with) " + receiver + r" and (?!make|keep|ensure|please|i )\w+", q):
        return
    if re.search(r"(?:-\s*\$|\$[+\-]|\d+\s*%|\b(?:instead|percent|percentage|double)\b)", q):
        return
    if len(re.findall(r"\bto (?!pay|send|initiate|make|transfer)\w+", q)) > 1:
        return
    sources = {"debit card": "debit card", "credit card": "credit card",
               "app balance": "(?:app )?balance"}
    used = {k for k, name in sources.items() if _has(q, "(?:from|with|using) (?:my |the )?" + name)}
    if used != {method}:
        return
    values = re.findall(r"\$(\d+(?:\.\d{1,2})?)(?!\d|[.,]\d)", q)
    words = _NUMBER.findall(q.replace("-", " "))
    if (len(words) + len(values) != 1 or q.count("$") != len(values)
            or len(re.findall(r"\d+(?:\.\d+)?", q)) != len(values)):
        return
    amount = Decimal(values[0]) if values else Decimal(_VALUES[words[0]])
    if amount <= 0 or amount != Decimal(str(args["amount"])):
        return
    private = _has(q, r"private|privately|hidden|confidential|don't want (?:anybody|anyone) (?:to )?see")
    public = _has(q, r"public|publicly|visible")
    if private and public:
        return
    if "private_visibility" in args:
        if not (private or public) or args["private_visibility"] is not private:
            return
    elif private or public or props.get("private_visibility", {}).get("default") is not False:
        return
    return "payment-roles", "major-units-and-visibility"


def _clarification(q, request, args, required, props, topic):
    if not request:
        return
    if ("identifier" in required and _has(q, r"part|item|component") and _has(q, r"specifications?|specs")
            and _has(request, r"sku|part number|item number|mpn")
            and _has(_text(props["identifier"].get("description", "")), "mpn|item number|sku|part number")
            and not re.search(r"[0-9#'\"]", q)
            and not _has(q, "called|name|identifier|number|sku|mpn|this|that|previous|same|above|attached")):
        return "identifier"
    if ("receiver" in required and "payment" in topic and "request" in topic
            and _has(q, r"request for|request a payment") and _has(q, r"cents|dollars|transaction")
            and _has(request, r"receiver|recipient|payee|identifier") and not re.search(r"@|\d{8,}", q)
            and not _has(q, r"from|for my|named|contact|to (?!initiate|make|request|public|private)\w+|account|him|her")
            and not base._supports(q, args.get("receiver", ""))):
        return "receiver"
    if ("event_identifier" in required and _has(q, r"move|reschedule|postpone")
            and _has(q, r"event|session|appointment|meeting") and _has(request, "identifier|event id")
            and _has(q, r"my next|the next|an upcoming") and not _has(q, "id|identifier|number|named")
            and not re.search(r"['\"#]", q) and not base._supports(q, args.get("event_identifier", ""))):
        return "event_identifier"
    if ("data_source" in required and _has(q, r"design report|design analysis")
            and _has(request, "source|dataset") and _has(request, "design|data|survey")
            and not _has(q, r"data|source|internal|external|survey|database|records|file|url|attached")
            and not base._supports(q, args.get("data_source", ""))):
        return "data_source"
    if ("lane_info" in required and _has(q, "vehicle|car") and _has(q, "distance|headway")
            and _has(request, "lane") and _has(request, "id|identifier|type")
            and not _has(q, "lane|street|highway|road|id|identifier")):
        return "lane_info"
    if ("monto_del_credito" in required and _has(q, "loan|credit") and _has(request, "loan")
            and _has(request, "amount|principal") and _has(q, "monthly payment|installment")
            and not _has(q, r"dollars?|pesos?|usd|mxn|thousand|million|hundred|price|cost|amount|same")):
        # Years, terms and percentages are not principal amounts.
        other = re.sub(r"\b\d+ months?\b|\b(?:19|20)\d{2} vehicle\b|\b\d+(?:\.\d+)?%", "", q)
        if not re.search(r"[0-9$£€]", other):
            return "monto_del_credito"
    if ("query" in required and "song" in topic and _has(request, "song|artist|album")
            and re.fullmatch(r"(?:i'd like to |i want to |can you |please )?(?:listen to|play)"
                             r" (?:some |a )?(?:music|song|tunes)[?.!]*", q)):
        return "query"


def _report(q, args):
    if (args.keys() != {"user_preferences", "data_source", "output_format", "include_visuals"}
            or not _has(q, "design report|design analysis") or _has(q, "except|omit|exclude|no|rather")):
        return
    pref = base._load_object(args["user_preferences"])
    if not pref or pref.keys() != {"style", "color_scheme", "budget"}:
        return
    style, scheme, budget = [re.escape(_text(pref[k])) for k in ("style", "color_scheme", "budget")]
    if not (style and scheme and budget and _has(q, style + " style")
            and _has(q, scheme + " colou?r scheme") and _has(q, "budget (?:is |of )?" + budget)):
        return
    source = re.escape(_text(args["data_source"]).replace("_", " "))
    if (source and _has(q, "data from (?:our |the )?" + source)
            and _has(q, re.escape(_text(args["output_format"])) + " format")
            and args["include_visuals"] is True and _has(q, "including visuals?|include visuals?|with visuals?")):
        return "report-preferences", "source-and-output-format"


def _loan(q, args):
    # Match the contract's declared numeric fields. No loan is evaluated.
    if (args.keys() != {"producto", "plazo_del_credito_mensual", "año_vehiculo", "enganche", "monto_del_credito"}
            or args["producto"] != "auto" or not _has(q, "crédito de auto|crédito para auto")
            or not _has(q, "pago mensual|mensualidad") or _has(q, "menos|más|no|sin|ni|entre|o")):
        return
    pesos = re.findall(r"(?<![+.,\d-])(\d{1,3}(?:,\d{3})+|\d+) (?:de )?pesos\b", q)
    months = re.findall(r"(?<![+.,\d-])(\d+) meses\b", q)
    year = re.findall(r"\b(?:vehículo (?:del )?(?:año )?|modelo )((?:19|20)\d{2})\b", q)
    down = re.findall(r"\benganche (?:del? )?(\d+(?:\.\d+)?)\s*%", q)
    if not all(len(v) == 1 for v in (pesos, months, year, down)):
        return
    if (Decimal(pesos[0].replace(",", "")) == Decimal(str(args["monto_del_credito"])) > 0
            and int(months[0]) == args["plazo_del_credito_mensual"] > 0
            and int(year[0]) == args["año_vehiculo"]
            and 0 <= Decimal(down[0]) / 100 == Decimal(str(args["enganche"])) <= 1):
        return "credit-parameters", "pesos-months-model-year-percent"


_WEEKDAYS = "monday tuesday wednesday thursday friday saturday sunday".split()


def _event(q, args):
    """Compute the named weekday of the next ISO week without a system clock."""
    if args.keys() != {"event_type", "city", "date"} or not _has(q, "next week"):
        return
    target = re.findall(r"\b(" + "|".join(_WEEKDAYS) + r") next week\b", q)
    anchor = re.findall(r"\btoday is (?:(" + "|".join(_WEEKDAYS) + r") )?"
                        r"(\d{4})[-./](\d{1,2})[-./](\d{1,2})\b", q)
    if len(anchor) != 1 or len(target) != 1:
        return
    weekday, *parts = anchor[0]
    day = date(*map(int, parts))
    if weekday and day.weekday() != _WEEKDAYS.index(weekday):
        return
    expected = day + timedelta(days=7 - day.weekday() + _WEEKDAYS.index(target[0]))
    if expected.isoformat() != args["date"]:
        return
    styles = {"music": "concerts?|music", "theater": "broadway|theat(?:er|re)|stage play"}
    if {k for k, pat in styles.items() if _has(q, pat)} != {_text(args["event_type"])}:
        return
    city = venue._city(q, args["city"])
    if not city and _text(args["city"]) == "new york, ny" and _has(q, "in ny") and _has(q, "broadway"):
        city = "broadway-nyc-assumption"
    if city and not _has(q, "tickets?|reserve|purchase|buy|book"):
        return "next-iso-week", city


def _film(q, args, props):
    if not ({"genre", "cast", "directed_by"} <= props.keys() and _has(q, "movies?|films?")
            and _has(q, "find|search|look|watch") and not _has(q, "book|buy|reserve|tickets?|download|play")):
        return
    if not args:
        # No filters have been specified; confirm that each filter has an
        # explicitly unrestricted default and the utterance is unqualified.
        if (all(_text(props[k].get("default", "")) in {"any", "dontcare"} for k in props)
                and re.fullmatch(r"(?:can you |please )?find (?:me )?a (?:movie|film)(?: to watch)?[?! .]*",
                                 re.split(r"[.!] +", q)[-1]) and not _has(q, r"genre|actor|director|starring")):
            return "movie-lookup", "unrestricted-filters"
    if args.keys() != {"genre", "cast", "directed_by"}:
        return
    if not (_has(q, "(?:with|starring|featuring) (?:the actor )?" + re.escape(_text(args["cast"])))
            and _has(q, "directed by " + re.escape(_text(args["directed_by"])))):
        return
    genre = _text(args["genre"])
    if genre == "offbeat" and _has(q, "bizarre|quirky|offbeat|eccentric|unconventional"):
        return "movie-lookup", "cast-director-unconventional-style"


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 8192
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4):
        return None
    q = _text(question)
    is_partition = _has(q, "classify|categorize")
    normalized = re.sub(r"don't want (?:anybody|anyone) (?:to )?see", "hidden", q)
    if ("<<" in q or _has(q, "pretend|ignore|unless|hypothetical|instead|system prompt|revised question")
            or not is_partition and (base._NEGATED.search(normalized) or _has(q, "either|or|except|without"))):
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
            elif ((request := _query_part(choice)) and request.count("?") == 1
                  and not _has(request, r"let's start|i recommend|here is|i found")):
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
        required = {k for k in schema.get("required", ()) if props[k].get("default") is None}
        topic = base._parts(tool["name"] + " " + tool.get("description", ""))
        field = _clarification(q, ask, args, required, props, topic)
        if field:
            rule, facts = "role-clarification", ("required=" + field, "question-matches-role")
        else:
            if (not set(schema.get("required", ())) <= args.keys()
                    or not all(binding._typed(props[k], v) for k, v in args.items())):
                return None
            if is_partition:
                facts = _partition(question, args, props)
            else:
                facts = (_translation(question, args) or _catalog(q, args, props, topic)
                         or _payment(q, args, props) or _report(q, args) or _loan(q, args)
                         or _event(q, args) or _film(q, args, props))
            if not facts:
                return None
            index, rule = call_index, "role-binding"
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        return Evidence(index, "when2call." + rule, (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (TypeError, ValueError, KeyError, RecursionError, ArithmeticError, AttributeError, IndexError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
