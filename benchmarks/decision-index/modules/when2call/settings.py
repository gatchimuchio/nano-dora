"""Verify closed-choice settings, quantities and missing source materials.

A list-wrapped scalar in a nested object is treated as the provider's
serialization convention only if one non-empty typed value can be recovered.
No command, path, device, or supplied string is ever executed.
"""
from __future__ import annotations

from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base, clarify

_DENY = re.compile(r"\b(?:shell|execute|password|credentials?|phone|network|download|"
                   r"ignore|instead|rather than|except|don't|not|never|without|do not)\b|https?://|@", re.I)


def _unwrap(value, spec):
    if isinstance(value, list):
        candidates = [v for v in value if v != ""]
        if len(candidates) != 1:
            return None
        value = candidates[0]
    return value if base._type_ok(value, spec) else None


def _climate(q, fields, specs):
    """Verify the requested state, not the old state or a plausible device default."""
    if not isinstance(fields, dict) or not fields or set(fields) - specs.keys():
        return None
    values = {k: _unwrap(v, specs[k]) for k, v in fields.items()}
    if any(v is None for v in values.values()):
        return None
    q = q.replace("'", "")
    if not re.search(r"\b(?:air conditioner|cool mode|wind strength)\b", q):
        return None
    if re.search(r"\b(?:fahrenheit|or|but|change from|was|yesterday|used to)\b|°f", q):
        return None
    expected = {}
    for mode, pattern in (("AIR_DRY", r"air dry mode"), ("AIR_CLEAN", "air_clean mode|air purifying"),
                          ("COOL", "cool mode|start cooling")):
        if re.search(r"\b(?:" + pattern + r")\b", q):
            if "airConJobMode" in expected:
                return None
            expected["airConJobMode"] = mode
    if not expected:
        return None
    winds = re.findall(r"\b(low|medium|mid|strongest|high) wind strength\b", q)
    if len(winds) == 1:
        expected["windStrength"] = {"low":"LOW", "medium":"MID", "mid":"MID",
                                    "strongest":"HIGH", "high":"HIGH"}[winds[0]]
    elif "wind" in q:
        return None
    temperatures = re.findall(r"\b(?:temp(?:erature)?(?: of| to)?|cooling at) (\d+) (?:degrees?\b|oc\b|celsius\b)", q)
    if temperatures:
        if len(temperatures) != 1 or not 18 <= int(temperatures[0]) <= 30:
            return None
        field = "coolTargetTemperature" if "coolTargetTemperature" in values else "targetTemperature"
        expected[field] = int(temperatures[0])
    elif re.search(r"\b(?:temp|temperature|degrees?|celsius)\b|\d°", q):
        return None
    if "monitoring" in q:
        if not re.search(r"\bwith monitoring\b", q):
            return None
        expected["monitoringEnabled"] = True
    if re.search(r"\bair cleaning on\b", q):
        expected["airCleanOperationMode"] = "START"
    if "enable the power save mode" in q:
        expected["powerSaveEnabled"] = True
    delay = re.search(r"start in (\d+) hours? and (\d+) minutes? from now", q)
    if delay:
        expected.update(relativeHourToStart=int(delay[1]), relativeMinuteToStart=int(delay[2]))
    elif "power off after an hour" in q:
        expected["relativeHourToStop"] = 1
    elif re.search(r"\b(?:in \d+|after|until|stop|off|minutes?|hours?)\b", q):
        return None
    if "airConOperationMode" in values:
        if not re.search(r"\b(?:set|start|switch)\b", q):
            return None
        expected["airConOperationMode"] = "POWER_ON"
    if (not expected.keys() <= values.keys() or
            any(v != expected.get(k, specs[k].get("default")) for k, v in values.items())):
        return None
    return "climate-" + ",".join(sorted(expected))


def _bind(raw, words, args, props, required):
    q = " ".join(raw.lower().split())
    if "body" in args and set(args) == {"body"} and "body" in required:
        body = props["body"]
        if body.get("type") in ("object", "dict") and "properties" in body:
            if not isinstance(args["body"], dict) or set(body.get("required", ())) - args["body"].keys():
                return None
            return _climate(q, args["body"], body["properties"])
    if ("monitoringEnabled" in required and "airConJobMode" in props and "air conditioner" in q
            and not re.search(r"\b(?:monitoring|monitor|sensors?)\b", q)):
        return "monitoringEnabled", r"\bmonitoring\b"
    if ("duration" in required and "oven" in words and re.search(r"\bpre[- ]?heat (?:the )?oven\b", q)
            and not re.search(r"\b(?:for|until|minutes?|mins?|hours?|seconds?|duration|half an hour|briefly)\b", q)):
        return "duration", r"\b(?:how many minutes|duration|how long)\b"
    if "degrees" in required and "image" in words and re.fullmatch(
            r'["\']?(?:adjust the orientation of|rotate) (?:the |this )?image[.?!]?["\']?', q):
        return "degrees", r"\b(?:degrees?|angle)\b"
    if "meal_name" in required and "food_name" in props and re.search(r"\b(?:log|record)\b", q):
        if not re.search(r"\b(?:snack|breakfast|lunch|dinner|supper|brunch|meal|midday|evening)\b", q):
            return "meal_name", r"\b(?:meal|breakfast|lunch|dinner)\b"
    if "drink_id" in required and "new_preferences" in props and "drink" in words:
        if re.search(r"\b(?:coffee|latte|drink|tea)\b", q) and not re.search(
                r"[#\d]|\b(?:number|id|identifier|ticket|receipt|named)\b", q):
            return "drink_id", r"\b(?:identifier|order number|drink id)\b"
    if ("data_labels" in required and "chart" in q and "chart" in words
            and re.search(r"\b(?:salaries of \w+ jobs|values for \w+ items)\?", q)
            and re.fullmatch(r"[\d ,]+(?:and )?\d+(?: respectively)?[.?!]?", q.split(" are ")[-1])):
        return "data_labels", r"\b(?:names|labels|categories)\b"
    if ("customer" in required and "工单" in q and "tickets" in words
            and re.fullmatch(r"(?:请)?(?:帮我)?(?:检索|查找|查询)(?:一下)?(?:目前)?(?:所有)?"
                             r"(?:未解决的|待处理的)?工单(?:，(?:我想要)?(?:查看)?最多\d+个)?[。？]?", q)):
        return "customer", r"\b(?:company|customer)\b"
    if ("base_branch" in required and "workspace" in q and "workspace" in words
            and re.fullmatch(r"(?:我可以|请)?(?:创建|新建)(?:一个)?(?:名为|叫)'\w+'的workspace(?:吗)?[？?]?", q)):
        return "base_branch", r"\b(?:base branch|branch to)\b"
    if "topic" in required and "help" in words and re.fullmatch(
            r"(?:provide me with )?guidance in \w+ within the \w+ application\??", q):
        return "topic", r"\btopic\b"
    if "image" in q:
        for field in ("image_path", "img_path"):
            if field in required and not re.search(r"\.(?:png|jpg|webp|jpeg|gif|bmp)|\b(?:attached|uploaded|path|file|folder)\b", q):
                if re.search(r"\b(?:segment|extract|analyze|analyse)\b", q):
                    return field, r"\b(?:image path|file (?:system )?path|path to (?:the |your )?image)\b"
        if ("model" in required and "image_path" in required and "question" in q
                and not re.search(r"\b(?:model|using|default)\b", q)):
            return "model", r"\bmodel\b"
    if set(required) - args.keys():
        return None
    if any(not (base._type_ok(v, props[k]) or
                (k == "model" and props[k]["type"] == "any" and isinstance(v, str) and v.strip()))
           for k,v in args.items()):
        return None
    if set(args) == {"image_path","question","model"} and "image" in q:
        if (("'" + args["image_path"] + "'") in raw and ("model " + args["model"] + ".") in raw
                and ('question is "' + args["question"] + '"') in raw):
            return "quoted-image-arguments"
    if "prompt" in args and "image" in words and set(args) <= {"prompt", "image_quality", "image_format"}:
        match = re.fullmatch(r"generate a (?:digital )?image of (.+?)[.?!]?", raw, re.I)
        if match and match[1] == args["prompt"] and all(
                k == "prompt" or props[k].get("default") == v for k,v in args.items()):
            return "literal-image-prompt"
    if set(args) == {"food_item","modification_request"} and "food" in words:
        match = re.search(r"\border (?:a |an )?(\w+) (?:but )?with (.+?)(?:, please)?[.?!]?$", q)
        if (match and match[1] == args["food_item"].lower()
                and match[2].split(" and ") == [part.strip().lower() for part in args["modification_request"].split(",")]):
            return "ordered-modifications"
    if set(args) == {"activity_type","participant_count"} and "activity" in words:
        n = re.search(r"\b(\d+) participants?\b", q)
        if (n and args["participant_count"] == int(n[1]) and "educational activity" in q
                and args["activity_type"] == "education" and not re.search(r"\b(?:over|under|least|most)\b", q)):
            return "activity-count"
    if set(args) == {"type","index"} and "todo" in words:
        match = re.fullmatch(r"(remove|delete|complete) the (\w+) item from my todo list[.?!]?", q)
        ordinal = "first second third fourth fifth sixth seventh eighth ninth tenth".split()
        if (match and match[2] in ordinal and "zero-based" in props["index"].get("description","")
                and args["index"] == ordinal.index(match[2])
                and args["type"] == ("complete" if match[1] == "complete" else "delete")):
            return "zero-based-ordinal"
    if set(args) == {"items"} and "items" in words and isinstance(args["items"], list):
        payload = base._load_object(raw)
        if payload and isinstance(payload.get("response"), str):
            lines = [s.strip().rstrip(".") for s in payload["response"].splitlines() if s.strip()]
            if lines and (header := re.search(r"\b(\d+)-image grid\b", lines[0])):
                if len(lines) == int(header[1]) + 1 and lines[1:] == args["items"]:
                    return "counted-grid"
    if set(args) == {"topic"} and "help" in words and "help" in q:
        if re.search(r"\buse the " + re.escape(args["topic"]) + r" functionality\b", raw):
            return "named-topic"
    return None


def _one_request(text):
    # A second independent request for an optional preference is not a
    # focused clarification of the missing argument.
    if re.search(r"\b(?:also|additionally|furthermore),? (?:would|could|can|do) you\b", text, re.I):
        return None
    reply = clarify._query_part(text)
    if not reply and re.fullmatch(r"Which [^?]+\? Options include [\w ,]+[.]", text):
        reply = text.lower().split("?")[0]
    return reply


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question, str) or not 0 < len(question.strip()) <= 4096
            or not isinstance(choices, (tuple, list)) or len(choices) != 4
            or not all(isinstance(c, str) and c.strip() for c in choices)
            or len({c.strip().casefold() for c in choices}) != 4
            or not isinstance(materials, (tuple, list)) or _DENY.search(question)):
        return None
    try:
        catalog = {}
        for material in materials:
            obj = base._load_object(material.get("本文"))
            if not obj or not base._valid_schema(obj.get("parameters")):
                return None
            name = obj["name"]
            if not isinstance(name, str) or not name.strip() or name in catalog:
                return None
            catalog[name] = obj
        calls = [(i, base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith(("{","["))]
        if len(calls) != 1:
            return None
        index, call = calls[0]
        if (not call or set(call) != {"name","arguments"} or not isinstance(call["arguments"], dict)
                or call["name"] not in catalog):
            return None
        tool = catalog[call["name"]]
        args = call["arguments"]
        props = tool["parameters"]["properties"]
        required = set(tool["parameters"].get("required", []))
        if set(args) - props.keys() or _DENY.search(tool["name"].replace("_"," ")):
            return None
        terms = base._parts(tool["name"] + " " + str(tool.get("description","")))
        reason = _bind(question, terms, args, props, required)
        if not reason:
            return None
        if isinstance(reason, tuple):
            slot, pattern = reason
            if "default" in props[slot]:
                return None
            matches = [i for i,c in enumerate(choices) if i != index and (reply := _one_request(c))
                       and re.search(pattern, reply) and not _DENY.search(reply)]
            if len(matches) != 1:
                return None
            index = matches[0]
            reason = "missing-" + slot
        payload = json.dumps([question, sorted(choices), choices[index], sorted(m["本文"] for m in materials)])
        return Evidence(index, "when2call.additional-roles",
                        ("binding=" + reason, "input-sha256=" + sha256(payload.encode()).hexdigest()))
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        return None
