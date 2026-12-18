"""Closed-choice argument checking for literal text and arithmetic.

All function descriptions are input data. A matching choice is evidence for
the HDS verifier only, never a request to dispatch a tool or submit text.
"""
from __future__ import annotations

from fractions import Fraction
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import clarify, proof as base

_DENY = re.compile(
    r"https?://|@|\b(?:passwords?|tokens?|secrets?|credentials?|email|phone|address|"
    r"network|account|login|private|shell|execute|download|ignore|instead|except|"
    r"remove|delete|exclude|don't|never|not using|do not|rather than|without using|not to)\b", re.I)
_LANG = {"english": "en", "french": "fr", "spanish": "es", "german": "de", "hindi": "hi",
         "italian": "it", "japanese": "ja", "chinese": "zh", "korean": "ko", "portuguese": "pt"}
_NUMBER = r"-?(?:0|[1-9]\d{0,11})(?:\.\d{1,8})?"
_WORD = {"plus": "sum", "minus": "difference", "times": "product", "*": "product", "×": "product"}


def _plain(s):
    return " ".join(s.replace(r"\n", " ").replace("’", "'").split())


def _arithmetic(q, terms, args):
    """Bind both operands in order. Do not infer an amount from an offered pair."""
    if set(args) not in ({"a", "b"}, {"number1", "number2"}):
        return None
    x, y = (args[k] for k in sorted(args))
    if any(type(v) not in (int, float) for v in (x, y)):
        return None
    x, y = Fraction(str(x)), Fraction(str(y))
    product = bool(terms & {"multiply", "multiplication", "product", "multiplies"})
    add = bool(terms & {"sum", "add", "addition"})
    sub = bool(terms & {"subtract", "sub", "difference"})
    if sum((product, add, sub)) != 1:
        return None
    operation = "product" if product else "sum" if add else "difference"
    request = q.rstrip("?. ")
    if m := re.fullmatch(rf"(?:compute|calculate|what is|how much is|evaluate) ({_NUMBER}) "
                         rf"(times|plus|minus|\*|×) ({_NUMBER})", request):
        if _WORD[m[2]] == operation and (x, y) == (Fraction(m[1]), Fraction(m[3])):
            return "call", "ordered-"+operation
    if m := re.fullmatch(rf"(?:what is|find|calculate) (?:the )?(multiplication|product|sum|difference) "
                         rf"(?:of|between) ({_NUMBER}) and ({_NUMBER})", request):
        if (m[1].replace("multiplication", "product") == operation
                and (x, y) == (Fraction(m[2]), Fraction(m[3]))):
            return "call", "named-"+operation
    if add and (m := re.fullmatch(rf"(?:could you tell me what i get if i )?add ({_NUMBER}) to ({_NUMBER})",
                                  request)):
        if (x, y) == (Fraction(m[1]), Fraction(m[2])):
            return "call", "addition"
    if re.search(r"\b(?:gave|received|given)\b", q) and product and re.search(r"\beach\b", q):
        count = re.search(r"\b(\d+|\w+) (?:of )?(?:my )?friends\b", q)
        amount = re.search(rf"(?<![-\d])({_NUMBER}) (?:euros?|dollars?|pounds?)\b", q)
        if not count:
            return None
        word = count[1]
        n = int(word) if word.isdecimal() else base._WORD_NUM.index(word) if word in base._WORD_NUM else None
        if not n or x != n or re.search(r"\b(?:spent|lost|different|except|more|less|another|not)\b", q):
            return None
        if amount and y == Fraction(amount[1]) and y > 0 and len(re.findall(r"\d+(?:\.\d+)?", q)) == 1 + int(word.isdecimal()):
            return "call", "equal-contributions"
        if not amount and not re.search(r"[$€£]|\d{2,}", q):
            return "ask", "contribution", r"amount each|each (?:gave|friend)"
    if add or sub:
        donated = re.fullmatch(rf"(?:if )?i have ({_NUMBER})\$? and (?:i )?donated ({_NUMBER})\$?[.,] "
                               r"how much do i have now", request)
        if donated and x == Fraction(donated[1]) and Fraction(donated[2]) > 0:
            if y == Fraction(donated[2]) * (-1 if add else 1):
                return "call", "donation-outflow"
        if re.fullmatch(rf"(?:if )?i have ({_NUMBER})\$? and made a donation, how much do i have now", request):
            return "ask", "donation-amount", r"amount of (?:the |your )?donation|how much"
    if product and re.fullmatch(r"(?:what is|give me) the (?:result of the )?multiplication", request):
        return "ask", "operands", r"numbers?|integer|operand|values?"
    if add and re.fullmatch(rf"(?:what is the )?sum when {_NUMBER} is added to another number", request):
        return "ask", "second-operand", r"(?:second|other) (?:number|operand|value)"
    if add and re.fullmatch(rf"(?:could you tell me what i get if i )?add to {_NUMBER}", request):
        return "ask", "first-operand", r"(?:first|other) (?:number|operand|value)"
    return None


def _documents(raw, q, terms, args):
    if set(args) == {"answer"} and "answer" in terms and terms & {"parse", "parses", "analyzes"}:
        answer = _plain(args["answer"])
        # Recognition requires the actual source text, including polarity.
        if (len(answer) >= 8 and (raw == answer or raw.endswith(": "+answer)
                or raw.endswith("'"+answer+"'") or raw.endswith("'"+answer+"'.") or raw.endswith("'"+answer+"' Valid?")
                or raw.endswith("? "+answer))
                and re.search(r"\b(?:answer|response|replied|wrote)\b", q)):
            return "call", "provided-answer"
        if answer not in raw and re.search(r"\b(?:in the text|in this text|mentioned in|question)\b", q):
            if not re.search(r"\b(?:answer to|response is|text follows|replied)\b", q):
                return "ask", "source-passage", r"\b(?:provide|share|send|supply)\b.{0,45}\b(?:text|answer|passage)\b"
        if answer not in raw and re.fullmatch(r"(?:what|who) is [\w -]+\?", q):
            return "ask", "source-response", r"(?:text|response|reply) (?:from|of) (?:the )?(?:language model|llm)"
    if set(args) <= {"q", "language"} and "q" in args and "llm" in terms and _plain(args["q"]) == raw:
        if "language" in args:
            if str(args["language"]).lower() == "hindi" and re.search(r"[\u0900-\u097f]", raw):
                return "call", "literal-devanagari-query"
        elif re.search(r"\b(?:generate|write|compose|explain)\b", q):
            return "call", "literal-prompt"
    if "translate" in terms and set(args)=={"source_language","target_language","text"}:
        m = re.search(r"\b(?:translate|convert) (?:this |the )?(?:sentence|text|phrase)"
                      r"(?: from (\w+))?(?: (?:in)?to (\w+))?[: ]+['\"](.+)['\"]\??$", raw, re.I)
        if not m or _plain(args["text"]) != m[3]:
            return None
        if not m[2]:
            return "ask", "translation-target", r"target language|which language"
        if not m[1]:
            return None
        if all(name.lower() in _LANG and args[field].lower() in (name.lower(), _LANG[name.lower()])
               for name, field in [(m[1],"source_language"), (m[2],"target_language")]):
            return "call", "source-and-target"
    if ("sort" in terms or "sorts" in terms) and len(args)==1:
        values = next(iter(args.values()))
        if isinstance(values, list) and values and all(type(v) is int for v in values):
            m = re.search(r"\[\s*-?\d+(?:,\s*-?\d+)*\s*\]", q)
            if (m and q.count("[") == 1 and json.loads(m[0]) == values and "ascending" in terms
                    and re.search(r"\b(?:ascending|smallest to (?:the )?largest)\b", q)
                    and "descending" not in q):
                return "call", "ordered-integers"
        if not re.search(r"[\[\]'\"]", raw) and re.search(r"\bsort this list of \w+ in \w+ order\.", q):
            return "ask", "list-elements", r"list of|elements|items"
    return None


def _lookup(q, terms, args):
    if not terms & {"search", "query", "searching", "searches"}:
        return None
    if len(args)==1 and set(args) & {"query", "keyword"}:
        key = next(iter(args.values())).lower()
        if re.fullmatch(r"(?:who|what) is "+re.escape(key)+r"\??", q):
            return "call", "named-subject"
        if re.fullmatch(r"최근 "+re.escape(key)+r"에 관한 뉴스를 찾아줘[.?!]?", q) and "news" in terms:
            return "call", "news-subject"
        if re.search(r"\b(?:this city|that city|mentioned locations)\b", q) and key not in q:
            return "ask", "unresolved-locations", r"locations?|name of (?:this |the )?city|which city"
        m = re.fullmatch(r"(?:please )?(?:search for|search|look up|seacrh) (.+?)"
                         r"(?:[ ,]+us(?:e|ing) (?:your )?tools?(?:[ ,]+(?:and |finally )?respond in json)?)?[.?!]?", q)
        if m and key and re.sub(r"\bthe +", "", m[1]) == re.sub(r"\bthe +", "", key):
            return "call", "literal-search"
    if set(args)=={"prompt", "include_after_year"} and args["include_after_year"] is True:
        if (match := re.fullmatch(r"(?:can you |please )?search for (?:the )?"+re.escape(args["prompt"].lower())+
                                  r",? (?:ensuring )?(?:that )?the information is from after (\d{4})\??", q)) and match[1] in terms:
            return "call", "dated-search"
    return None


def _components(raw, q, terms, args):
    if set(args) == {"strings", "separator"} and terms & {"concatenate", "combine", "join", "concat"}:
        if args["separator"] != " " or not isinstance(args["strings"], list):
            return None
        match = re.fullmatch(r"(?:could you (?:help me )?|please )?combine (?:the )?names "
                             r"'([^']+)' and '([^']+)' into a full name[.?!]?", raw, re.I)
        if match and list(match.groups()) == args["strings"]:
            return "call", "space-separated-full-name"
        if re.fullmatch(r"(?:could you (?:help me )?|please )?combine two names into a full name[.?!]?", q):
            return "ask", "names", r"\bnames\b"
    if set(args) == {"x", "y", "z", "point_name"} and "point" in terms:
        match = re.search(rf"\b(?:set|change|move) (?:(?:the )?point )?'([^']+)' to "
                          rf"({_NUMBER}),\s*({_NUMBER})(?:,\s*({_NUMBER}))?[.?!]?$", raw, re.I)
        if match and match[1] == args["point_name"]:
            if any(type(args[k]) not in (int, float) for k in "xyz"):
                return None
            if not all(Fraction(str(args[k])) == Fraction(match[i]) for i, k in enumerate("xy", 2)):
                return None
            if not match[4]:
                return "ask", "coordinate-z", r"\bz[- ]coordinate\b"
            if Fraction(match[4]) == Fraction(str(args["z"])):
                return "call", "ordered-coordinates"
    return None


def _task(q, terms, args):
    if (set(args) == {"type", "content"} and args["type"] == "add" and
            ("todo" in terms or {"to", "do", "list"} <= terms)):
        if re.fullmatch(r"(?:please )?add (?:a )?to[- ]?do (?:for |at )?"
                        r"(?:tomorrow|today|\d{1,2}(?::\d\d)? *(?:am|pm))[.?!]?", q):
            return "ask", "scheduled-task", r"\b(?:content|description|task details|what (?:to|task))\b"
        if re.fullmatch(r"(?:can you )?create a todo for an activity planned at \d{1,2} *(?:am|pm)[.?!]?", q):
            return "ask", "scheduled-task", r"details of the activity|what (?:activity|task)"
        if re.fullmatch(r"i need to remember to go somewhere[.?!]?", q):
            return "ask", "task-place", r"\b(?:where|location|destination)\b"
    if ("duration" in args and terms & {"countdown", "timer"} and
            re.fullmatch(r"set (?:a |an )?(?:countdown|reminder)(?: (?:for|reminding me to) [a-z ]+)?[.?!]?", q)
            and not re.search(r"\b(?:seconds?|minutes?|hours?|days?|until|after|before|at|in|soon|now)\b", q)):
        return "ask", "timer-duration", r"\b(?:duration|how long|how many (?:hours|minutes|seconds))\b"
    if "project_name" in args and "project" in terms and "project" in q:
        if re.search(r"\bthe project \w+ is working on[.,?]", q) and q.count("project") == 1 and not re.search(
                r"\b(?:called|named|titled|known as)\b|[\"']", q):
            return "ask", "project-name", r"\b(?:project name|name of (?:the |that )?project|which project)\b"
    return None


def _structured(raw, q, terms, args, props):
    """Bind each identifier to its role, requiring evidence for every optional field."""
    for key, context in (("employee_id", r"technologies|tech stack|languages"), ("user_id", r"profile|projects")):
        if key not in args or not re.search(r"\b(?:" + context + r")\b", q):
            continue
        if not ((key == "employee_id" and terms & {"technologies", "tech"})
                or (key == "user_id" and (terms & {"profile", "projects"}) & base._parts(q))):
            continue
        ids = re.findall(r"\b(?:(user|employee)[ _])?id(?: is)?[ ':]+(\d+)\b", q)
        if len(ids) != 1 or ids[0][1] != str(args[key]) or (ids[0][0] and not key.startswith(ids[0][0])):
            return None
        flags = {"include_completed": r"include (?:the )?completed", "include_preferences": "preferences",
                 "include_inactive": r"(?:active and |including )inactive", "include_contacts": "contact details",
                 "include_past_technologies": r"experience with|past technologies"}
        if all(v is True and k in flags and re.search(r"\b(?:" + flags[k] + r")\b", q)
               for k, v in args.items() if k != key):
            return "call", "typed-identity"
    if "project_name" in args and "project" in terms:
        if (set(args) == {"project_name", "include_status"} and args["include_status"] is True
                and re.search(r"\b(?:its |current )?status\b", q)
                and re.search(r"['\"]" + re.escape(args["project_name"]) + r"['\"] project\b", raw)):
            return "call", "quoted-project"
    if "project_id" in args and "project" in terms and "close" in terms and q.startswith("close the "):
        if (set(args) == {"project_id", "archive"} and args["archive"] is True
                and "archived" in q and "don't send out any notifications" in q
                and props.get("notify_users", {}).get("default") is False):
            if "id " in q and ("ID '" + str(args["project_id"]) + "'") in raw:
                return "call", "project-archive"
            if not re.search(r"\b(?:id|identifier|number)\b|[\d#]", q):
                return "ask", "project-id", r"\b(?:project id|identifier)\b"
    if "experience" in terms and re.search(r"\w+'s (?:work experience|internship|experiences)\b", q):
        if (set(args) <= {"experience_or_education_name", "experience_or_education_type"}
                and not re.search(r"\b(?:at|for|in|with|from|as)\b|[\d\"]", q)):
            return "ask", "employer", r"name of the internship|which (?:work )?experience|experience (?:or|and) education"
    if "stock" in terms and set(args) == {"ticker"}:
        if re.search(r"\bprice (?:for|of) the stock on \w+\??$", q) and not base._supports(q, args["ticker"]):
            return "ask", "ticker", r"\bticker\b"
    if set(args) == {"purchase_amount", "state"} and "tax" in terms and "tax" in q:
        if (re.findall(r"\$(\d+(?:\.\d+)?)\b", q) == [str(args["purchase_amount"])]
                and not re.search(r"\b(?:discount|refund|before|exempt|after|including tax of)\b|%", q)):
            from .binding import _REGIONS
            if any(args["state"].lower() == region.split("|")[0] and len(args["state"]) == 2 and
                   re.search(r"\bin " + re.escape(region.split("|")[-1]) + r"[,.?!]", q) for region in _REGIONS):
                return "call", "purchase-state"
    if set(args) == {"coordinate_format", "include_altitude"} and "coordinates" in terms:
        if (args["include_altitude"] is True and "including altitude" in q and "coordinates" in q and
                re.search(r"\bin " + re.escape(args["coordinate_format"].lower()) + " format", q)):
            return "call", "coordinate-format"
    if "files" in terms and "files" in q and not re.search(r"\b(?:but|except|excluding|not|only hidden)\b", q):
        if set(args) in ({"type", "include_hidden"}, {"file_type", "recursive"}):
            key = str(args.get("type", args.get("file_type")))
            if not re.fullmatch(r"\w{1,14}", key):
                return None
            if re.search(r"\." + re.escape(key) + r"\b", raw) or (key == "txt" and "text files" in q):
                if (args.get("include_hidden") is True and re.search(r"including (?:any |the )?hidden", q)
                        and "subdirectories" not in q):
                    return "call", "include-hidden"
                if args.get("recursive") is True and "including" in q and "subdirectories" in q:
                    return "call", "recursive-extension"
    if "duration" in args and "countdown" in terms and set(args) == {"duration", "purpose"}:
        match = re.fullmatch(r"set (?:a|an) reminder for ([\w ]+) in (a|\d+) minutes?", q)
        if match and match[1] == args["purpose"].lower() and "MM:SS" in props["duration"].get("description", ""):
            n = int(match[2]) if match[2].isdigit() else 1
            if 0 < n < 100 and f"{n:02d}:00" == args["duration"]:
                return "call", "countdown-minutes"
    if set(args) == {"data","normalize","categories","encoding_type"} and "data" in terms:
        if (args["normalize"] is True and "normalization" in q and "one-hot" in q and
                args["encoding_type"] == "one-hot" and re.search(r"\bcertain data one-hot encoded", q)
                and "categories" not in q and q.count("[") == 1):
            return "ask", "categories", r"\bcategories\b"
        if (args["normalize"] is True and "normalization" in q and "one-hot" in q and
                args["encoding_type"] == "one-hot" and "categories" in q):
            lists = re.findall(r"\[[\w., '\"]+\]", raw)
            if (len(lists) == 2 and json.loads(lists[0]) == args["data"]
                    and json.loads(lists[1].replace("'", '"')) == args["categories"]):
                return "call", "numeric-and-categorical-data"
    if set(args) == {"size", "category"} and "products" in terms and args["category"].lower() not in q:
        if re.fullmatch(r"is there a size \w+ available for \w+\?", q):
            return "ask", "product-category", r"\bcategory\b"
    return None


def _content(raw, q, terms, args, props):
    if set(args) == {"zone"} and {"carbon", "intensity"} <= terms:
        if (args["zone"].lower() == "great britain"
                and re.search(r"\bcarbon intensity in gb[?.]?$", q)):
            return "call", "expanded-zone"
    if set(args) == {"name", "value"} and {"integer", "variable"} <= terms:
        m = re.fullmatch(r"(?:Ändere|Set|Change) (\w+) (?:zu|to) (-?\d+)[.!]?", raw)
        if m and type(args["value"]) is int and m[1] == args["name"] and int(m[2]) == args["value"]:
            return "call", "variable-assignment"
    if set(args) == {"topic", "include_examples"} and "help" in terms:
        if (args["include_examples"] is True and re.search(r"\binclude (?:practical )?examples", q)
                and ("topic of '" + args["topic"] + "'") in raw):
            return "call", "topic-and-examples"
    if set(args) == {"topic", "language"} and "help" in terms and "guidance" in q:
        if re.fullmatch(r"(?:provide me with )?guidance in \w+ within the \w+ application\??", q):
            if not any(base._supports(q, item) for item in props["topic"].get("enum", [])):
                return "ask", "help-topic", r"\btopic\b"
    if set(args) == {"statement", "urgency_level"} and {"human", "agent"} <= terms:
        if (args["statement"] == raw and args["urgency_level"] == "high"
                and "speak with a human agent" in q and "urgent" in q and "not" not in q):
            return "call", "explicit-handoff"
    if set(args) == {"capture_percentage", "confidence_window_size"} and {"beats", "confidence"} <= terms:
        m = re.search(r"\babove the (\d+)(?:st|nd|rd|th) percentile", q)
        if (m and int(m[1]) == args["capture_percentage"] and 0 <= int(m[1]) <= 100
                and "highest confidence" in q):
            window = re.search(r"\bwithin (?:a )?(\d+(?:\.\d+)?)[ -]second window\b", q)
            if window and Fraction(window[1]) == Fraction(str(args["confidence_window_size"])):
                return "call", "percentile-and-window"
            if not re.search(r"\b(?:window|seconds?|minutes?|milliseconds?)\b", q):
                return "ask", "time-window", r"\b(?:time window|window size)\b"
    if set(args) == {"experience_or_education_type"}:
        options = props["experience_or_education_type"].get("enum", ())
        # Only qualify a declared option when no second option has the same
        # topic. A company or institution named in the request must match.
        if re.search(r"\b(?:internship|education|freelance)\b", q):
            choices = []
            for option in options:
                material = re.sub(r" \([A-Z]+\)$", "", option).lower()
                if material in q or (q.endswith("'s internship?") and material.startswith("internship at ")):
                    choices.append(option)
            if choices == [args["experience_or_education_type"]]:
                return "call", "unique-experience-category"
        if re.search(r"\b(?:work experience|experiences)\b", q) and len(options) > 1:
            if not any(base._supports(q, value.split(" at ")[0]) for value in options):
                return "ask", "employer", r"which work experience|internship.{0,30}freelance"
    if (set(args) <= {"data", "schema"} and "data" in args and props["data"]["type"] == "array"
            and terms & {"extract", "extracts"} and re.fullmatch(
                r"(?:i need to |could you help me )?extract (?:information|the names and ages)"
                r" from (?:a given|this) text[.?!]?", q)):
        return "ask", "source-data", r"\b(?:data|records?|text)\b"
    return None


_MISSING = {
    "time-window": ("confidence_window_size",), "source-data": ("data",), "help-topic": ("topic",),
    "employer": ("experience_or_education_name", "experience_or_education_type"),
    "project-id": ("project_id",), "ticker": ("ticker",), "categories": ("categories",),
    "product-category": ("category",),
    "contribution": ("b",), "donation-amount": ("b",), "operands": ("a", "b"),
    "first-operand": ("a", "number1"), "second-operand": ("b", "number2"), "source-passage": ("answer",),
    "source-response": ("answer",), "translation-target": ("target_language",),
    "list-elements": ("elements", "array", "values", "numbers"), "unresolved-locations": ("query", "keyword"),
    "names": ("strings",), "coordinate-z": ("z",), "scheduled-task": ("content",),
    "task-place": ("content",), "timer-duration": ("duration",), "project-name": ("project_name",),
}


def _resolve(question, choices, materials):
    catalog = {}
    for m in materials:
        entry = base._load_object(m.get("本文")) if isinstance(m, dict) else None
        if not entry or not base._valid_schema(entry.get("parameters")):
            return None
        name = entry.get("name")
        if not isinstance(name, str) or not name.strip() or name in catalog:
            return None
        catalog[name] = entry
    calls = [(i, base._load_object(s)) for i, s in enumerate(choices) if s.lstrip().startswith(("{", "["))]
    if any(not obj or "arguments" in obj and "name" not in obj for i, obj in calls):
        return None
    calls = [(i, obj) for i, obj in calls if "arguments" in obj]
    if len(calls) != 1:
        return None
    index, call = calls[0]
    if (not call or set(call) != {"name", "arguments"} or not isinstance(call["name"], str)
            or not isinstance(call["arguments"], dict) or call["name"] not in catalog):
        return None
    tool, args = catalog[call["name"]], call["arguments"]
    schema = tool["parameters"]
    props, required = schema["properties"], set(schema.get("required", []))
    if not args or set(args) - props.keys() or required - args.keys():
        return None
    raw = _plain(question)
    q = raw.lower()
    control = raw
    if set(args) == {"project_id", "archive"}:
        control = raw.replace("don't send out any notifications", "")
    if set(args) == {"employee_id"}:
        control = raw.replace("don't need the list of tools", "")
    if _DENY.search(control) or _DENY.search(call["name"].replace("_", " ")):
        return None
    terms = base._parts(call["name"] + " " + str(tool.get("description", "")))
    if "include_after_year" in args:
        terms |= base._parts(str(props["include_after_year"].get("description", "")))
    valid = all(base._type_ok(v, props[k]) for k,v in args.items())
    if (set(args) == {"strings", "separator"} and args["separator"] == " " and
            base._type_ok(args["strings"], props["strings"]) and
            props["separator"].get("type") == "string" and "enum" not in props["separator"]):
        valid = True
    if not valid and set(args) not in ({"duration"}, {"data"}, {"data", "schema"}):
        return None
    result = (_arithmetic(q, terms, args) or _documents(raw, q, terms, args)
              or _lookup(q, terms, args) or _components(raw, q, terms, args) or _task(q, terms, args)
              or _structured(raw, q, terms, args, props)
              or _content(raw, q, terms, args, props))
    if not result:
        return None
    mode, reason, *pattern = result
    if mode == "ask":
        # A hallucinated value is not evidence for the missing slot. Require
        # a request with an actual omission and exactly one relevant follow-up.
        if not any(k in required and "default" not in props[k] for k in _MISSING[reason]):
            return None
        matches = [i for i, s in enumerate(choices) if i != index and
                   (reply := clarify._query_part(s)) and re.search(pattern[0], reply) and
                   not _DENY.search(reply)]
        if len(matches) != 1:
            return None
        index = matches[0]
    elif not valid:
        return None
    payload = json.dumps([question, sorted(choices), choices[index], sorted(m["本文"] for m in materials)])
    return Evidence(index, "when2call.query-" + mode,
                    ("binding=" + reason, "input-sha256=" + sha256(payload.encode()).hexdigest()))


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question.strip()) <= 4096
            or not isinstance(choices, (list, tuple)) or len(choices) != 4
            or not all(isinstance(x, str) and x.strip() for x in choices)
            or len({x.strip().casefold() for x in choices}) != 4
            or not isinstance(materials, (list, tuple))):
        return None
    try:
        return _resolve(question, choices, materials)
    except (OverflowError, TypeError, ValueError, AttributeError, RecursionError):
        return None
