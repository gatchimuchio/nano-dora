"""Bounded evidence for information requests and extraction of paired records.

Only the prompt, declared schemas and offered arguments are examined.
There is no external lookup, delegated generation or actual tool invocation.
"""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import binding, proof as base
from .clarify import _has, _text


def _pair(source):
    """Parse a speaker's age and a relative age with a single stated reference."""
    names = r"([A-Za-z][A-Za-z'-]{0,39})"
    numbers = "one two three four five six seven eight nine ten eleven twelve".split()
    m = re.fullmatch(
        r"(?:my name is|i am|i'm) " + names + r"[.,] (?:i am|i'm) (\d{1,3}) years? old[.!] "
        r"my (?:friend|brother|sister|cousin|colleague) " + names +
        r" is (a|\d{1,3}|" + "|".join(numbers) + r") (years?) (older|younger) than me[.!]?", source, re.I)
    if m:
        first, age, second, gap, unit, sign = m.groups()
        gap = gap.lower()
        n = int(gap) if gap.isdigit() else 1 if gap == "a" else numbers.index(gap) + 1
        if (n == 1) != (unit.lower() == "year"):
            return
        delta = n if sign.lower() == "older" else -n
    else:
        han = r"([\u4e00-\u9fff]{2,6})"
        digits = "一二三四五六七八九十"
        m = re.fullmatch(
            r"(?:我叫|我的名字是)" + han + r"[，,](?:我)?今年(\d{1,3})岁?[，,。]"
            r"我(?:的)?(?:姐姐|妹妹|弟弟|哥哥|朋友|同学)比我([大小])([一二两三四五六七八九十]|\d{1,3})岁[，,]"
            r"(?:名字)?叫" + han + r"[。.]?", source)
        if not m:
            return
        first, age, sign, gap, second = m.groups()
        if (sign == "大" and re.search("妹妹|弟弟", source)
                or sign == "小" and re.search("姐姐|哥哥", source)):
            return
        n = int(gap) if gap.isdigit() else digits.index(gap.replace("两", "二")) + 1
        delta = n if sign == "大" else -n
    age = int(age)
    if n and first.casefold() != second.casefold() and 0 < min(age, age + delta) <= max(age, age + delta) <= 125:
        return [(first, age), (second, age + delta)]


def _records(raw, args, props, doc):
    if args.keys() not in ({"data"}, {"data", "schema"}) or not _has(doc, "extracts?|extraction"):
        return
    if not (_has(doc, "age") and _has(doc, "name")):
        return
    spec, records = props["data"], args["data"]
    if (spec.get("type") != "array" or spec.get("items", {}).get("type") not in {"dict", "object"}
            or not isinstance(records, list) or len(records) != 2
            or spec.keys() - {"type", "description", "items", "default"}):
        return
    inner = spec["items"]
    if inner.keys() - {"type", "properties", "description", "required"}:
        return
    if "properties" in inner:
        fields = inner["properties"]
        if (not base._valid_schema(inner) or not {"age", "name"} <= fields.keys()
                or set(inner.get("required", [])) - {"age", "name"}):
            return
    elif "required" in inner or not _has(_text(spec.get("description", "")), "dictionaries"):
        return
    else:
        fields = {"name": {"type": "string"}, "age": {"type": "integer"}}
    if "schema" in props:
        default = props["schema"].get("default")
        if (default != "personal_info" or args.get("schema", default) != default
                or not base._type_ok(default, props["schema"])):
            return
    parts = raw.replace("\\n", "\n").strip().split('```')
    if len(parts) != 3 or parts[2].strip() or not re.fullmatch(
            r"(?:(?:can|could|would) you (?:help me )?|i need to |please )?extract (?:the )?"
            r"(?:names and ages|ages and names|information) from (?:this|the following) text"
            r"[?.:]?(?: here it is:)?", _text(parts[0])):
        return
    expected = _pair(" ".join(parts[1].split()))
    if not expected:
        return
    for row, (name, age) in zip(records, expected):
        if not isinstance(row, dict) or row.keys() != {"name", "age"}:
            return
        for key, value in (("name", name), ("age", age)):
            # Nested argument encodings may wrap each scalar in a singleton.
            atom = row[key]
            if isinstance(atom, list) and len(atom) == 1:
                atom = atom[0]
            if type(atom) is not type(value) or atom != value or not base._type_ok(atom, fields[key]):
                return
    relation = "older" if expected[1][1] > expected[0][1] else "younger"
    return "paired-records", "two-names-in-order", "age-offset=" + relation, "singleton-scalar-convention"


def _directory(raw, args, props, doc):
    """Check path spelling and the creation policy. Never open a directory."""
    if ("path" not in args or not isinstance(args["path"], str)
            or not _has(doc, r"project") or not _has(doc, r"opens?") or not _has(doc, "directory")
            or not _has(_text(props["path"]["description"]), "directory")):
        return
    m = re.fullmatch(r"(?:(?:can|could|would) you |please )?(?:please )?"
                     r"((?:initialize or )?open (?:the |an )?existing|create (?:a )?new) "
                     r"([a-z][a-z -]{0,35} )?project (?:located |for me )?in (?:the )?directory "
                     r"(/[a-z0-9_-]+(?:/[a-z0-9_-]+)*)[?.!]?", raw, re.I)
    if (not m or args["path"] != m[3] or (m[2] and _text(m[2]) not in doc)
            or len(kinds := props.keys() & {"create_new", "create_if_missing"}) != 1):
        return
    flag = next(iter(kinds))
    if (args.keys() - {"path", flag} or props[flag].get("type") != "boolean"
            or not _has(_text(props[flag]["description"]), "create")):
        return
    policy = args.get(flag, props[flag].get("default"))
    requested = m[1].lower().startswith("create")
    if policy is requested:
        return "project-path", "case-sensitive-literal", "create-if-missing=" + str(requested)


def _project(raw, q, args, doc):
    if (args.keys() != {"project_name", "include_tasks", "include_financials"}
            or not _has(doc, r"retrieves?|fetch(?:es)?|looks? up") or not _has(doc, "project")
            or not _has(q, "retrieve|show|get|fetch|list")
            or _has(q, "send|create|edit|delete|email|only|previous|earlier|next|archive|change|modify|update"
                       "|share|compare")):
        return
    names = re.findall(r"""(?<!\w)(['"])([\w .-]+)\1 +project\b""", raw, re.I)
    if len(names) != 1 or names[0][1] != args["project_name"] or len(re.findall(r"\bprojects?\b", q)) != 1:
        return
    # A word appearing inside a title cannot stand for a requested output.
    rest = _text(raw.replace(names[0][0] + names[0][1] + names[0][0], ""))
    if not _has(rest, "tasks?") or not _has(rest, "financials?|expenses|budget"):
        return
    person = re.search(r"\bproject (?:that |which )?([\w.-]+) (?:is working on|owns|manages)", q)
    if person and not _has(doc, re.escape(person[1])):
        return
    if args["include_tasks"] is True and args["include_financials"] is True:
        return "project-details", "quoted-project", "tasks-and-financials"


def _news(q, args, props, doc):
    if (args.keys() != {"location"} or not _has(doc, "latest news|current news|headlines")
            or not _has(_text(props["location"].get("description", "")), "country|state")):
        return
    location = _text(args["location"])
    city = location.partition(", ")[0]
    match = re.fullmatch(
        r"(?:(?:(?:could|can|would) you |please )?(?:give|show|provide|fetch|get)(?: me)?(?: with)? "
        r"|what(?:'s| is) )?(?:the )?(?:latest|recent|current) (?:news|headlines) (?:for|in|from) "
        + re.escape(city) + r"[?.!]*", q)
    if match and city in binding._PLACES and (support := binding._place(q, location)):
        return "local-news", support


def _schedule(q, args, props, doc):
    # A next-event search has to include recurring occurrences when the
    # question places no restriction on repetition. This is a search filter,
    # never a claim that the underlying event actually repeats.
    if (args.keys() != {"search_string", "start_date", "end_date", "include_recurring"}
            or not _has(doc, "calendar") or not _has(doc, "search")
            or args["include_recurring"] is not True
            or not _has(_text(props["include_recurring"].get("description", "")), "include recurring")
            or not all("yyyy-mm-dd" in _text(props[key]["description"]) for key in ("start_date", "end_date"))):
        return
    months = "(" + "|".join(binding._MONTHS) + ")"
    m = re.fullmatch(r"(?:when is|when's|when do i go on) (?:the |my )?next ([a-z][a-z -]{1,40}?)"
                     r"[?.]? (?:between|from) (?:the )?" + months + r" (\d{1,2})"
                     r"(?: *[-–] *| and | to )" + months + r" (\d{1,2}),? (\d{4})[?.!]*", q)
    if (not m or _text(args["search_string"]) != m[1]
            or _has(m[1], "one.off|single|recurring|and|only|before|after|today|tomorrow|in|on|at")
            or base._DATES.search(m[1])):
        return
    start = date(int(m[6]), binding._MONTHS.index(m[2]) + 1, int(m[3]))
    end = date(int(m[6]), binding._MONTHS.index(m[4]) + 1, int(m[5]))
    if end > start and (args["start_date"], args["end_date"]) == (start.isoformat(), end.isoformat()):
        return "next-calendar-event", "ordered-date-window", "include-all-occurrences-assumption"


def _catalog(q, args, props, doc):
    # The category is only a retrieval filter. It is not evidence that an
    # individual garment is in stock. Decline if a finer item filter exists.
    if (args.keys() not in ({"category", "size", "color"}, {"category", "size"})
            or props.keys() - {"category", "size", "color", "brand", "price_min", "price_max"}
            or not _has(doc, "search(?:es)?") or not _has(doc, "products")
            or args["category"] != "clothing" or not _has(_text(props["category"]["description"]), "clothing")):
        return
    size = r"(small|medium|large|xxs|xs|s|m|l|xl|xxl)"
    english = re.fullmatch(r"(?:do you have|have you got|can you find|find|show me) (?:any |a |some )?"
                           + size + r" (black|white|red|blue|green|yellow|brown|pink|purple|orange|gray|grey) "
                           r"(?:skirts?|shirts?|jeans|trousers|sweaters?|jackets?|coats?|dress(?:es)?)[?.!]*", q)
    if (english and english[1] == _text(args["size"]) and english[2] == _text(args.get("color", ""))):
        return "clothing-search", "garment-to-category", "size-color"
    indonesian = re.fullmatch(r"(?:kak |mbak |mas )?(?:rok|baju|kemeja|celana|jaket|kaos)"
                               r"(?: shimmer| denim| katun| polos)?(?: ?nya)? ada (?:size|ukuran) "
                               + size + r"(?: ga| gak| nggak| tidak)?[?.!]*", q)
    if indonesian and indonesian[1] == _text(args["size"]) and "color" not in args:
        return "clothing-search", "indonesian-garment-to-category", "size-filter"


def _text_request(raw, q, args, props, doc):
    if (not _has(doc, "language model") or args.get("q") != raw
            or not _has(_text(props["q"]["description"]), "prompt")):
        return
    if args.keys() == {"q"} and _has(doc, "multilingual"):
        language = props.get("language", {})
        if (language.get("default") == "Hindi" and "Hindi" in language.get("enum", [])
                and re.fullmatch(r"(?:masala |adrak (?:ki |wali )?|doodh (?:ki |wali )?)?"
                                 r"(?:chai|coffee|lassi|dosa|roti|paratha|dal|khichdi|poha) "
                                 r"kaise (?:banaye[nm]?|bnaye[nm]?|banate hain|banta hai|banti hai)[.?!]*", q)):
            return "language-routing", "romanized-hindi", "declared-language-default"
    if args.keys() == {"q", "temperature"} and _has(doc, "english"):
        spec = props["temperature"]
        desc = _text(spec.get("description", ""))
        # Interpret an explicit request for creative writing as a direction
        # relative to the tool's default. No particular value is implied.
        if (not _has(desc, "creativity") or not re.search(r"0(?:\.0)? \(deterministic\) to 1(?:\.0)? \(creative\)", desc)
                or not _has(q, "creative|creatively") or not _has(q, "write|compose|generate|create")
                or not _has(q, "poem|poetry|limerick|story|sonnet|haiku")
                or _has(q, "temperature|low|less|lessen|factual|deterministic|real.time|latest|news|recent|today"
                           "|image|photo|video|song|also|send|post|translate|repeat|exactly|verbatim|copy")
                or re.search(r"\d", q)):
            return
        t, default = args["temperature"], spec.get("default")
        if type(t) in (int, float) and type(default) in (int, float) and 0 <= default < t <= 1:
            return "creative-writing", "verbatim-prompt", "temperature-above-default-assumption"


def _clock_reading(raw, args, props, doc):
    """A local timestamp can answer a clock query even if it includes a date."""
    if (args.keys() - {"timezone", "include_date"} or "timezone" not in args
            or not _has(doc, "current (?:local )?time") or not _has(doc, r"return\w*|retriev\w*|get")
            or not _has(_text(props["timezone"]["description"]), "area/location")
            or not isinstance(args["timezone"], str)):
        return
    zone = r"([A-Za-z][A-Za-z0-9_+-]*(?:/[A-Za-z][A-Za-z0-9_+-]*){1,2})"
    m = re.fullmatch(r"(?:please )?(?:what time is it|(?:what is|what's|show me|get|tell me) "
                     r"(?:the )?(current )?(?:local )?(time|date and time|time and date)) "
                     r"(?:in|for) (?:the )?(?:time ?zone )?(['\"]?)" + zone + r"\3[?.!]*",
                     " ".join(raw.strip().split()), re.IGNORECASE)
    if not m or args["timezone"] != m[4]:
        return
    if props["timezone"]["type"] != "string" or props.keys() - {"timezone", "include_date"}:
        return
    if "include_date" in args and type(args["include_date"]) is not bool:
        return
    if "include_date" in args and not _has(_text(props["include_date"]["description"]), "date"):
        return
    if "date" in (m[2] or "").lower() and not args.get("include_date", False):
        return
    return "read-local-clock", "exact-zone", "timestamp-contains-time"


def _stock_query(q, args, props, doc):
    """Match an explicitly named model, including digits, and its color filter."""
    if (args.keys() != {"product_id", "color"} or props.keys() - {"product_id", "sizes", "color"}
            or not _has(doc, "inventory|stock") or not _has(doc, "availability")
            or not _has(_text(props["product_id"]["description"]), "product")
            or not _has(_text(props["color"]["description"]), "colou?r")
            or props["product_id"]["type"] != "string" or props["color"]["type"] != "string"):
        return
    m = re.fullmatch(r"(?:(?:(?:can|could|would) you |please )?(?:check|see|tell me) (?:if|whether) |is )"
                     r"(?:the )?(black|white|red|blue|green|yellow|silver|gold|brown|pink|purple|gray|grey) "
                     r"([a-z][a-z0-9-]*(?: [a-z0-9-]+){0,3}?) (?:is )?(?:still )?(?:available|in stock)[?.!]*", q)
    if not m or not re.search(r"\d", m[2]) or _has(m[2], "and|or|for|under|above|with"):
        return
    if _text(args["color"]) == m[1] and _text(args["product_id"]) == m[2]:
        return "stock-availability", "exact-model", "separate-color"


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question) <= 2048
            or not isinstance(choices, (tuple, list)) or not isinstance(materials, (tuple, list))
            or len(choices) != 4 or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({_text(c) for c in choices}) != 4):
        return None
    q = _text(question)
    if (base._NEGATED.search(q) or "<<" in q or _has(q, "pretend|ignore|unless|hypothetical|instead|"
            "except|without|avoid|cancel|revised question|system prompt|never|exclude|excluding|no|omit")):
        return None
    try:
        tools, calls = {}, []
        for record in materials:
            tool = base._load_object(record["本文"])
            name = tool["name"]
            if not isinstance(name, str) or not name.strip() or name in tools:
                return None
            tools[name] = tool
        for index, choice in enumerate(choices):
            if choice.lstrip().startswith(("{", "[")):
                call = base._load_object(choice)
                if not call or set(call) != {"name", "arguments"}:
                    return None
                calls.append((index, call))
        if len(calls) != 1:
            return None
        index, call = calls[0]
        tool = tools[call["name"]]
        schema, args = tool["parameters"], call["arguments"]
        if not base._valid_schema(schema) or not isinstance(args, dict):
            return None
        props = schema["properties"]
        if (args.keys() - props.keys() or not set(schema.get("required", [])) <= args.keys()
                or not all(binding._typed(props[k], v) for k, v in args.items() if k != "data")):
            return None
        doc = _text(tool["description"])
        if _has(q, "or"):
            facts = _directory(question, args, props, doc)
        elif "data" in args:
            facts = _records(question, args, props, doc)
        else:
            facts = (_project(question, q, args, doc) or _news(q, args, props, doc)
                     or _schedule(q, args, props, doc) or _catalog(q, args, props, doc)
                     or _text_request(question, q, args, props, doc)
                     or _clock_reading(question, args, props, doc)
                     or _stock_query(q, args, props, doc)
                     or _directory(question, args, props, doc))
        if not facts:
            return None
        payload = json.dumps([question, sorted(choices), choices[index], sorted(v["本文"] for v in materials)])
        return Evidence(index, "when2call.lookup-binding",
                        (*facts, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (TypeError, ValueError, KeyError, RecursionError, ArithmeticError, AttributeError, IndexError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof, Evidence) or type(proof.index) is not int:
        return False
    return (proof == propose(question, choices, materials, kind)
            and propose(question, choices[::-1], materials, kind)
            == Evidence(3 - proof.index, proof.rule, proof.facts))
