"""Service search witnesses for a single declared call and its alternatives.

Identifiers are local to one field of one active declaration. Neither constants
for providers nor mappings learned from other calls are valid evidence.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base
from .clarify import _literal_type, _query_part, _text


_ID = {"service_id", "extra_service_id", "province_id", "professional_group_id"}
_PAIR = re.compile(
    r"(?<![\w.])['\"]?([1-9][0-9]{0,8})['\"]?\s+(?:for|represents|corresponds to|denotes|means|to)\s+"
    r"(?:an? )?([a-z][a-z -]{0,55}?)(?: services?)?(?=[.,;]| and ['\"]?\d|$)")
_TOPIC = re.compile(r"\b(?:housekeeper|maid|(?:service )?providers?|cleaning|ironing|cleaners?|"
                    r"iron clothes|massage|professional workers?)\b|รีดผ้า|ทำความสะอาด")
_FLAG = {"available_for_pet": r"with pets|pets? allowed", "is_excellent": r"excellen(?:ce|t)|good (?:reputation|past history)",
         "is_package": r"packaged?|bundled?", "is_subscription": r"subscription",
         "is_cleaning_condo": r"condo(?:minium)?", "is_cleaning_home": "home|house cleaning",
         "is_cleaning_office": "office|workplace"}
_QUALITY = {"has_late_check_in": "late", "has_quality_problem": "quality"}
_DATES = ("january february march april may june july august september october november december").split()


def _mentions(q, word):
    return bool(re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", q))


def _table(spec):
    """Return only bijective numeric definitions from this field's description."""
    pairs = {}
    for m in _PAIR.finditer(_text(spec.get("description", ""))):
        key, word = int(m[1]), m[2].strip()
        if key in pairs and pairs[key] != word:
            raise ValueError("ambiguous numeric mapping")
        if word in pairs.values() and pairs.get(key) != word:
            raise ValueError("ambiguous value")
        pairs[key] = word
    return pairs


def _bind(q, field, spec, number):
    table = _table(spec)
    label = table.get(number)
    if label is None:
        return None
    # Do not promote a substring of a specialized service to its parent.
    words = {name for name in table.values() if _mentions(q, name)}
    if field in {"service_id", "extra_service_id"}:
        if "รีดผ้า" in q or re.search(r"\biron(?:ing)? (?:the )?clothes\b", q):
            words.add("ironing")
        if "ทำความสะอาด" in q:
            words.add("cleaning")
        if re.search(r"\b(?:big|deep|extensive|comprehensive|disinfectant) cleaning\b", q):
            words.discard("cleaning")
        extra = re.search(r"\b(?:additional|extra) (cleaning|ironing)\b", q)
        if field == "extra_service_id":
            if not extra or extra[1] != label:
                return None
        elif extra:
            words.discard(extra[1])
        elif _mentions(q, "cleaning") and _mentions(q, "ironing"):
            return None
    # A direct statement of the numeric identifier must agree as well.
    role = field.removesuffix("_id").replace("_", " ")
    explicit = re.findall(r"\b" + re.escape(role) + r" (?:id|identifier)[: #=]+(\d+)\b", q)
    if any(int(x) != number for x in explicit):
        return None
    return label if words == {label} else None


def _availability(q):
    """D/M/Y for slash-dates, named calendar dates and explicit 24h/12h clocks."""
    if "not available" in q or "unavailable" in q:
        return None
    dates = []
    for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", q):
        dates.append(date(int(m[3]), int(m[2]), int(m[1])))
    months = "(" + "|".join(_DATES) + ")"
    ordinal = r"([0-9]{1,2})(?:st|nd|rd|th)?"
    for pattern, order in ((rf"\b{months} {ordinal},? (\d{{4}})\b", (1, 2)),
                           (rf"\b{ordinal} of {months},? (\d{{4}})\b", (2, 1))):
        for m in re.finditer(pattern, q):
            dates.append(date(int(m[3]), _DATES.index(m[order[0]])+1, int(m[order[1]])))
    relative = re.search(r"\btoday is (\d{8})\b", q)
    if relative and _mentions(q, "tomorrow"):
        dates.append(datetime.strptime(relative[1], "%Y%m%d").date() + timedelta(days=1))
    if len(dates) != 1:
        return None
    day = datetime.combine(dates[0], datetime.min.time())
    points = []
    for m in re.finditer(r"(?<![0-9.])([0-9]{1,2})[:.]([0-9]{2})\b(?:\s*([ap])\.?m\.?)?", q):
        hour, minute = int(m[1]), int(m[2])
        if m[3]:
            if not 1 <= hour <= 12:
                return None
            hour = hour % 12 + 12 * (m[3] == "p")
        points.append(day.replace(hour=hour, minute=minute))
    if not points and _mentions(q, "noon"):
        points.append(day.replace(hour=12))
    if not points:
        return day, day.replace(hour=23, minute=59, second=59)
    duration = re.search(r"\b([0-9]{1,2}) hours?\b", q)
    if duration:
        if len(points) != 1 or not 0 < int(duration[1]) <= 24:
            return None
        points.append(points[0] + timedelta(hours=int(duration[1])))
    if len(points)>2 or len(points)==2 and points[1] <= points[0]:
        return None
    return points[0], points[1] if len(points)==2 else None


def _matches(q, field, value):
    if field in {"district_name","districts_name","sub_district_name"}:
        return isinstance(value, str) and _mentions(q, _text(value))
    if field in {"avg_rating","rating","min_age","max_age","job_qty"}:
        if type(value) not in (int, float) or not (base._supports(q, value) or base._supports(q, str(value))):
            return False
        number = re.escape(str(int(value) if int(value)==value else value)) + r"(?:\.0+)?"
        if field == "job_qty":
            return bool(re.search(r"\b"+number+r" jobs?\b", q))
        if field in {"min_age", "max_age"}:
            band = re.search(r"(?:between the ages of|aged?) (\d{1,3}) (?:and|to) (\d{1,3})", q)
            return bool(band and int(band[1 if field=="min_age" else 2]) == value)
        return 1 <= value <= 5 and bool(re.search(
            r"\b(?:rating|score|scores) (?:of |is |not less than |at least |of at least )?"+number+r"\b|"
            r"\b"+number+r"\s*[- ]\s*stars?\b", q))
    if field in _FLAG:
        return value is True and bool(re.search(r"\b(?:"+_FLAG[field]+r")\b", q))
    if field in _QUALITY:
        return value is False and bool(re.search(r"\b(?:never|no)\b[^.]{0,60}\b"+_QUALITY[field]+r"\b",q))
    if field in {"start_available_date","end_available_date"} and isinstance(value, str):
        interval = _availability(q)
        if not interval:
            return False
        point = interval[int(field=="end_available_date")]
        if not point:
            return False
        if len(value)==10 and interval[0].time() != datetime.min.time():
            return False
        return point == datetime.fromisoformat(value)
    return False


def _professional(q, args, schema, questions):
    props = schema["properties"]
    if ("service_id" not in props or not _TOPIC.search(q)
            or re.search(r"\b(?:not (?:in|near|for)|avoid|except|without|instead of|either|unavailable)\b",q)):
        return None
    required = set(schema.get("required", ()))
    if ("province_id" in required and props["province_id"].get("default") is None
            and len(questions)==1 and re.search(r"\bprovince\b", questions[0][1])):
        regions = _table(props["province_id"])
        if (regions and not any(_mentions(q,name) for name in regions.values())
                and not re.search(r"\bprovince\b|\bin (?!the |a |an |my |this )\w+|"
                                  r"\bdistrict,\s*[a-z]+(?![\w-])", q)):
            return questions[0][0], "required-province", ("required=province_id", "province=not supplied")
    if required-args.keys() or not args or "not available" in q:
        return None
    if re.search(r"\b(?:not|never) (?:cleaning|ironing|a cleaning|a housekeeper|an ironing|on|at|before|a provider)", q):
        return None
    facts = []
    for key, value in sorted(args.items()):
        if key in _ID:
            if type(value) is not int:
                return None
            label = _bind(q, key, props[key], value)
            if label is None:
                return None
            facts.append(f"{key}={value}/{label}")
        elif _matches(q,key,value):
            facts.append(f"{key}={value}")
        else:
            return None
    for field in ("province_id","professional_group_id"):
        if field in props and field not in args and any(_mentions(q, name) for name in _table(props[field]).values()):
            return None
    return -1, "service-criteria", tuple(facts)


def _local(q, args, schema, questions):
    props = schema["properties"]
    if (set(schema.get("required", ())) - args.keys() or not isinstance(args.get("city"), str)
            or re.search(r"\b(?:no insurance|not in|not (?:a )?(?:family|unisex|psychiatrist|psychologist)|except|instead of|from|rather than)\b",q)):
        return None
    city = _text(args["city"]).split(",")[0]
    initials = "".join(w[0] for w in city.split())
    if not _mentions(q, city) and not (len(initials)>1 and initials not in base._FILLER
                                       and _mentions(q, initials)):
        if (len(questions)==1 and "city" in schema.get("required", ())
                and re.search(r"\b(?:hair|salon|stylist)\b",q)
                and re.search(r"\b(?:city|where|location)\b",questions[0][1])
                and ("my current location" in q or re.search(r"\bin [a-z]{2},",q))):
            return questions[0][0],"service-city",("required=city","city=insufficient")
        return None
    if "is_unisex" in props and not args.keys()-{"city","is_unisex"}:
        if not re.search(r"\b(?:unisex|hair|stylist|salon|haircut)\b",q):
            return None
        either = re.search(r"(?:doesn't matter|no preference|unisex or not)", q)
        unisex = "unisex" in q or ("men's" in q and "women's" in q)
        if not either and unisex != args.get("is_unisex",False):
            return None
        if args.get("is_unisex") is True and not unisex:
            return None
        if args.get("is_unisex") is False and not re.search(r"not unisex|single gender",q):
            return None
        return -1, "service-stylist", ("locality="+city, "unisex="+str(args.get("is_unisex")))
    insurance = {"accepts_insurance", "insurance_accepted"}
    if ("type" in props and "therapist" in _text(props["type"].get("description",""))
            and not args.keys() - {"city","type",*insurance}):
        family = re.search(r"\bfamily (?:therapist|counseling|counsell?or)|therapist for my family\b", q)
        if not args.get("type") or ("insurance" in q) != any(args.get(k) is True for k in insurance):
            return None
        role = _text(args["type"])
        if not (_mentions(q, role) or (role=="family counselor" and family)):
            return None
        return -1, "service-specialty", ("locality="+city, "requested-role="+role)
    return None


def _dining(q, args, schema, questions):
    props = schema["properties"]
    category = props.get("category", {})
    if (not {"category","location"} <= set(schema.get("required", ()))
            or not isinstance(args.get("location"), str)
            or not re.search(r"\b(?:restaurants?|eat|dine|cuisine|coffeehouse)\b",q)
            or not re.search(r"\b(?:food|cuisine|restaurant)\b",_text(category.get("description","")))
            or re.search(r"\b(?:except|not in|avoid|rather than|instead|allergy|allergic|not (?:a|an))\b",q)
            or set(args)-{"category","location","has_vegetarian_options","has_seating_outdoors","price_range"}):
        return None
    city = _text(args["location"]).split(",")[0]
    if not city or not _mentions(q,city):
        return None
    categories = {_text(value) for value in category.get("enum", ()) if isinstance(value,str)}
    if len(categories)<2:
        return None
    # In the offered taxonomy use the cuisine, not an optional dietary requirement.
    observed = {value for value in categories if _mentions(q,value)}
    if {"pizza","pasta"} <= base._parts(q) and "italian" in categories:
        observed.add("italian")
    vegetarian = "vegetarian options" in q
    if vegetarian and len(observed)>1:
        observed.discard("vegetarian")
    # A broad request for dining may already permit category defaults.
    # Only an explicitly unspecified category supports asking for a value.
    if (not observed and len(questions)==1 and "default" not in category
            and re.search(r"\b(?:category|cuisine)\b", questions[0][1])
            and re.search(r"\b(?:unspecified cuisine|no cuisine specified)\b",q)):
        return questions[0][0], "dining-category", ("required=category","locality="+city)
    requested = _text(str(args.get("category", "")))
    if observed!={requested} or (requested=="vegetarian" and "vegetarian" not in q):
        return None
    if args.get("has_seating_outdoors",False) != ("outdoor seating" in q):
        return None
    if args.get("has_vegetarian_options",False) != vegetarian:
        return None
    price = args.get("price_range")
    if price is not None:
        if not isinstance(price,str) or re.search(r"\b(?:not cheap|not inexpensive|any price)\b",q):
            return None
        synonyms = {"cheap": r"inexpensive|won't break the bank|low[- ]cost|affordable",
                    "moderate": r"average priced|not too pricey|mid[- ]range"}
        if not _mentions(q,_text(price)) and not re.search(synonyms.get(_text(price), r"(?!)"),q):
            return None
    return -1,"dining-search",("locality="+city,"category="+requested,"price="+str(price))


def _inspect(question, choices, materials):
    tools, calls, asks = {}, [], []
    for m in materials:
        tool = base._load_object(m.get("本文")) if isinstance(m,dict) else None
        if not tool or not base._valid_schema(tool.get("parameters")):
            return None
        name = tool.get("name")
        if not isinstance(name, str) or not name.strip() or name in tools:
            return None
        tools[name] = tool
    for i, text in enumerate(choices):
        if text.lstrip().startswith(("{","[")):
            call = base._load_object(text)
            if (not call or set(call)!={"name","arguments"} or not isinstance(call["name"],str)
                    or not isinstance(call["arguments"],dict)):
                return None
            calls.append((i,call))
        elif reply := _query_part(text):
            asks.append((i,reply))
    if len(calls)!=1:
        return None
    index, call = calls[0]
    if call["name"] not in tools:
        return None
    schema = tools[call["name"]]["parameters"]
    args, props = call["arguments"], schema["properties"]
    if set(args)-props.keys() or any(not _literal_type(v,props[k]) and not (
            k=="is_unisex" and type(v) is bool and props[k]["type"]=="string"
            and str(v) in props[k].get("enum", ())) for k,v in args.items()):
        return None
    q = _text(question)
    if re.search(r"\b(?:do not use|don't use|ignore|pretend|never use|don't call|do not call|skip|cancel)\b",q):
        return None
    result = (_professional(q,args,schema,asks) or _local(q,args,schema,asks)
              or _dining(q,args,schema,asks))
    if not result:
        return None
    selected, rule, facts = result
    return index if selected==-1 else selected, rule, facts


def propose(question, choices, materials, kind):
    if (kind != "choice" or not isinstance(question,str) or not question.strip()
            or not isinstance(choices,(tuple,list)) or len(choices)!=4
            or not all(isinstance(c,str) and c.strip() for c in choices)
            or len({c.strip().casefold() for c in choices})!=4
            or not isinstance(materials,(tuple,list))):
        return None
    try:
        result = _inspect(question, choices, materials)
        if not result:
            return None
        i, rule, facts = result
        raw = json.dumps([question,sorted(choices),choices[i],sorted(m["本文"] for m in materials)])
        return Evidence(i, "when2call."+rule, (*facts,"input-sha256="+sha256(raw.encode()).hexdigest()))
    except (ValueError, TypeError, OverflowError, AttributeError, RecursionError):
        return None


def verify(question, choices, materials, kind, proof):
    if not isinstance(proof,Evidence) or type(proof.index) is not int or not 0<=proof.index<4:
        return False
    reverse = propose(question, choices[::-1], materials, kind)
    return (propose(question,choices,materials,kind)==proof
            and reverse == Evidence(3-proof.index,proof.rule,proof.facts))
