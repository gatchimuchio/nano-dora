# SPDX-License-Identifier: Apache-2.0
"""Candidate-independent observations of explicit tool argument roles.

These grammars describe ordinary requests, not a particular function or
dataset. Unresolved values are never inferred. The declared field type and
role determine which observations can bind, and conflicting observations
invalidate the proposed call. No tool is executed.
"""
from dataclasses import dataclass
from datetime import date
import math
import re

from .explicit_tool_bindings import same_arguments
from .schema_contract import observation_kind
from .word_quantities import declared_count_role, role_cardinals

_NUM = r"(?<![\w.+-])(-?\d+(?:\.\d+)?)(?![\w]|[.,]\d)"
_MONTHS = ("January February March April May June July August September October "
           "November December").split()
_MONTH = "|".join(f"{m}|{m[:3]}\\.?" if len(m)>3 else m for m in _MONTHS)
_DATE = rf"(?:\d{{4}}[-/]\d{{1,2}}[-/]\d{{1,2}}|(?:{_MONTH})\s+\d{{1,2}}(?:st|nd|rd|th)?[,]?\s+\d{{4}}|\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{_MONTH})[,]?\s+\d{{4}})"
_CLOCK = r"(?:\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)|\d{1,2}:\d{2})"
_TEMPORAL = {"date", "time", "year", "month", "day", "hour", "minute", "duration", "timezone"}
_START = {"from", "origin", "departure", "start", "source"}
_END = {"to", "destination", "arrival", "end", "target"}
_COUNT_PREFIX = {"number", "num", "count", "quantity", "amount", "total", "of"}
_OPPOSITES = {
    "include": "exclude", "exclude": "include",
    "enable": "disable", "disable": "enable",
    "allow": "disallow", "disallow": "allow",
    "show": "hide", "hide": "show",
}
_UNCERTAIN = re.compile(r"\b(?:maybe|perhaps|approximately|either|or|if|unless|example|hypothetical|imagine|suppose|pretend|rather than|instead|at least|at most|more than|less than|minimum of|maximum of|up to|between|around)\b", re.I)


def _words(field):
    field = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", field)
    return tuple(re.findall(r"[a-z0-9]+", field.casefold()))


def _role(words):
    start = bool(set(words) & _START)
    end = bool(set(words) & _END)
    return "start" if start and not end else "end" if end and not start else None


def _number(raw, kind):
    try:
        value = float(raw) if "." in raw else int(raw)
        if type(value) is float and not math.isfinite(value):
            return None
        if kind == "integer":
            return int(value) if type(value) is int or value.is_integer() else None
        return value
    except (ValueError, OverflowError):
        return None


def _date(raw):
    s = raw.replace(",", "").strip()
    try:
        if re.fullmatch(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}", s):
            y, m, d = map(int, re.split(r"[-/]",s))
        else:
            s = re.sub(r"(?<=\d)(?:st|nd|rd|th)\b", "", s, flags=re.I)
            parts = [p for p in s.split() if p.casefold()!="of"]
            if len(parts)!=3:
                return None
            if parts[0].isdigit():
                d, named, y = parts
            else:
                named, d, y = parts
            m = next(i+1 for i, month in enumerate(_MONTHS)
                     if named.rstrip(".").casefold() in {month.casefold(),month[:3].casefold()})
            y,d=int(y),int(d)
        return date(y,m,d).isoformat()
    except (ValueError, StopIteration):
        return None


def _clock(raw):
    s = re.sub(r"[.\s]", "", raw.casefold())
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?(am|pm)?",s)
    if not m:
        return None
    h, minute, meridiem = int(m[1]), int(m[2] or 0), m[3]
    if meridiem:
        if not 1 <= h <= 12:
            return None
        h = h%12 + (12 if meridiem=="pm" else 0)
    elif m[2] is None:
        return None
    if not 0<=h<24 or not 0<=minute<60:
        return None
    return f"{h:02}:{minute:02}"


def _unique(values):
    out = []
    for value in values:
        if value is not None and not any(same_arguments(value, old) for old in out):
            out.append(value)
    return tuple(out)


def _label_pattern(words):
    return r"[\s_-]+".join(map(re.escape,words))


def _labels(words, count=False):
    if not words:
        return ()
    result = [words]
    if count:
        remainder = tuple(w for w in words if w not in _COUNT_PREFIX)
        if remainder and remainder != words:
            result.append(remainder)
    return tuple(result)


def _noun_forms(words):
    if not words:
        return ()
    last=words[-1]
    variants={last}
    # Grammatical count forms, no domain vocabulary or facts.
    irregular={"child":"children","person":"people","man":"men","woman":"women",
               "shelf":"shelves","leaf":"leaves","half":"halves","life":"lives",
               "wife":"wives","knife":"knives","wolf":"wolves","calf":"calves",
               "loaf":"loaves","thief":"thieves"}
    if last in irregular:
        variants.add(irregular[last])
    if last in irregular.values():
        variants.update(k for k,v in irregular.items() if v==last)
    if last.endswith("ies") and len(last)>3:
        variants.add(last[:-3]+"y")
    elif last.endswith("s") and not last.endswith(("ss","us","is")) and len(last)>3:
        variants.add(last[:-1])
    elif last not in irregular.values():
        variants.add(last[:-1]+"ies" if last.endswith("y") and len(last)>1 and last[-2] not in "aeiou" else last+"s")
    if last.endswith(("ch","sh","x","z","ss")):
        variants.add(last+"es")
    if last.endswith("es") and last[:-2].endswith(("ch","sh","x","z","ss")):
        variants.add(last[:-2])
    return tuple(words[:-1]+(v,) for v in sorted(variants))


def _numeric_values(question, words, kind):
    values=[]
    for label in _labels(words, count=True):
        # "2 adults" and "number of adults: 2" bind the quantity locally;
        # a nearby unrelated number is not an observation.
        for form in _noun_forms(label):
            phrase=_label_pattern(form)
            for m in re.finditer(_NUM + r"\s+(?:" + phrase + r")(?![\w-])",question,re.I):
                values.append(_number(m[1],kind))
        phrase=_label_pattern(label)
        for m in re.finditer(r"(?<![\w-])"+phrase+r"(?![\w-])\s*(?::|=|\bis\b|\bof\b|\bset to\b)\s*"+_NUM,
                             question,re.I):
            values.append(_number(m[1],kind))
    return values


def _boolean_values(question, words):
    if not words:
        return ()
    phrase=_label_pattern(words)
    result=[]
    for m in re.finditer(r"(?<![\w-])"+phrase+r"(?![\w-])\s*(?::|=|\bis\b|\bset to\b)\s*(true|false|yes|no)\b",question,re.I):
        result.append(m[1].casefold() in {"true","yes"})
    verb, subject=words[0],words[1:]
    if verb in _OPPOSITES and subject:
        # An explicit control plus its complete declared object is a
        # polarity observation, unlike a general yes/no guess.
        label=_label_pattern(subject)
        markers=[(verb, True), (_OPPOSITES[verb], False)]
        if verb in {"include","exclude"}:
            markers.extend([("including",verb=="include"),("excluding",verb=="exclude"),
                            ("with",verb=="include"),("without",verb=="exclude")])
        for action, polarity in markers:
            for m in re.finditer(r"\b"+action+r"\s+(?:the\s+)?"+label+r"(?![\w-])",question,re.I):
                # Only standalone explicit controls: do not extract from
                # a quoted string, a conditional or another predicate.
                if not re.search(r"\b(?:not|never|don't|do not)\s*$",question[max(0,m.start()-16):m.start()],re.I):
                    result.append(polarity)
    return result


def _temporal_pair(question, pattern, normalize):
    matches=[]
    for m in re.finditer(r"\bfrom\s+("+pattern+r")\s+(?:to|until|through)\s+("+pattern+r")(?![\w:])",question,re.I):
        a,b=normalize(m[1]), normalize(m[2])
        if a is not None and b is not None:
            matches.append((a,b))
    return tuple(dict.fromkeys(matches))


def _explicit_temporal(question, words, pattern, normalize):
    if not words:
        return ()
    phrase=_label_pattern(words)
    return tuple(normalize(m[1]) for m in re.finditer(
        r"(?<![\w-])"+phrase+r"(?![\w-])\s*(?::|=|\bis\b|\bon\b|\bat\b|\bof\b|\bset to\b)\s*("+pattern+r")(?![\w:])",
        question,re.I))


def _role_temporal(question, role, pattern, normalize):
    if role=="start":
        cue=r"(?:depart(?:ure|ing)?|leav(?:e|ing)|start(?:ing|s)?|begin(?:ning|s)?)"
    else:
        cue=r"(?:arriv(?:e|al|ing)|end(?:ing|s)?|finish(?:ing|es)?)"
    return tuple(normalize(m[1]) for m in re.finditer(
        r"\b"+cue+r"\s+(?:on|at|is|:)\s*("+pattern+r")(?![\w:])",question,re.I))


def _endpoint(raw):
    value=raw.strip().rstrip(".,?!").strip()
    if (not 1<=len(value)<=100 or not re.fullmatch(r"[\w][\w .,'’()/&-]*",value)
            or re.search(r"\b(?:and|or|with|without|then|from|to|for|via|on|at|during|before|after|by|using|through|as|in)\b",value,re.I)
            or re.fullmatch(r"[\d\s./:-]+",value) or _date(value) is not None or _clock(value) is not None):
        return None
    return value


def _location_pair(question):
    # Preserve the complete two endpoint phrases. Only cut off a suffix
    # whose grammar proves a new date/time/quantity clause.
    if len(re.findall(r"\bfrom\b",question,re.I))>1:
        return None
    matches=[]
    pattern=r"\b(?:from\s+([^;\n!?]{1,100}?)\s+(?:to|towards)\s+([^;\n!?]{1,160})|leav(?:e|ing)\s+([^;\n!?]{1,100}?)\s+for\s+([^;\n!?]{1,160}))"
    for m in re.finditer(pattern,question,re.I):
        left,right=(m[1],m[2]) if m[1] is not None else (m[3],m[4])
        if not left or not right:
            continue
        tail=re.search(rf"\s+(?:on\s+(?:{_DATE}|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|today|tomorrow)\b|at\s+{_CLOCK}(?![\w:])|(?:for|with)\s+\d+\b)",right,re.I)
        if tail:
            right=right[:tail.start()]
        right=re.sub(r"\s+please[.!]?$","",right,flags=re.I)
        a,b=_endpoint(left),_endpoint(right)
        if a and b:
            matches.append((a,b))
    pairs=tuple(dict.fromkeys(matches))
    return pairs[0] if len(pairs)==1 else None


def equivalent_observation(observed, proposed, spec=None):
    # A location's ordinary case and interword whitespace do not change
    # its role. Temporal forms are already converted to canonical strings.
    if type(observed) is str and type(proposed) is str:
        spec=spec or {}
        description=str(spec.get("description",""))
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}",observed):
            if spec.get("format")=="date" or re.search(r"yyyy-mm-dd",description,re.I):
                return observed==proposed
            return _date(proposed)==observed
        if re.fullmatch(r"\d{2}:\d{2}",observed):
            if re.search(r"hh:mm\b",description,re.I):
                return observed==proposed
            if re.fullmatch(r"\d{2}:\d{2}:00",proposed):
                proposed=proposed[:5]
            return _clock(proposed)==observed
        return " ".join(observed.casefold().split())==" ".join(proposed.casefold().split())
    return same_arguments(observed, proposed)


@dataclass(frozen=True)
class ArgumentBindings:
    values: dict
    conflicts: tuple[str,...]


def observe_arguments(question, properties):
    """Derive explicit typed slots without any proposed argument data."""
    if (not isinstance(question,str) or len(question)>12000 or not isinstance(properties,dict)
            or not all(isinstance(k,str) and isinstance(v,dict) for k,v in properties.items())):
        return ArgumentBindings({},())
    # Scope in a compound or quoted request is outside this grammar.
    # Let the existing general evaluator handle it; do not manufacture
    # a deterministic binding by ignoring alternatives or instructions.
    if (_UNCERTAIN.search(question) or re.search(r'["“”]|\b(?:not|never|don.t|do not)\b',question,re.I)
            or re.search(r"(?<!\w)'[^'\n]{1,200}'(?!\w)",question)):
        return ArgumentBindings({},())
    values={}
    conflicts=[]
    descriptors={k:_words(k) for k in properties}
    declared_roles={k:declared_count_role(v.get('description','')) for k,v in properties.items()}
    def labels_for(field):
        labels=list(_labels(descriptors[field],count=True))
        alias=declared_roles[field]
        if alias and not any(alias==other or alias in _labels(descriptors[key],count=True)
                             for key,other in declared_roles.items() if key!=field):
            labels.append(alias)
        return tuple(dict.fromkeys(labels))
    time_fields=[k for k,w in descriptors.items() if observation_kind(properties[k])=="string" and
                 ("time" in w or properties[k].get("format")=="time") and not ({"zone","timezone","duration"}&set(w))]
    date_fields=[k for k,w in descriptors.items() if observation_kind(properties[k])=="string" and
                 ("date" in w or properties[k].get("format")=="date")]
    location_roles={k:_role(w) for k,w in descriptors.items()
                    if observation_kind(properties[k])=="string"
                    and k not in time_fields and k not in date_fields
                    and not ((_TEMPORAL|{"id","identifier","code","number"}) & set(w))
                    and "enum" not in properties[k] and _role(w) is not None}
    location_pair=(_location_pair(question) if list(location_roles.values()).count("start")==1
                   and list(location_roles.values()).count("end")==1 else None)
    for field,words in descriptors.items():
        spec=properties[field]
        candidates=[]
        kind=observation_kind(spec)
        if kind in {"integer","number","float"}:
            # Do not reinterpret date/year or duration components as
            # free numeric counts; the original path handles them.
            if not (_TEMPORAL & set(words)) and _role(words) is None:
                candidates.extend(_numeric_values(question,words,kind))
                if not ({'id','identifier','code','year','serial','index'} & set(words)):
                    labels=labels_for(field)
                    for label in labels:
                        if label not in _labels(words,count=True):
                            candidates.extend(_numeric_values(question,label,kind))
                    patterns=tuple(tuple(_label_pattern(form) for form in _noun_forms(label)) for label in labels)
                    candidates.extend(role_cardinals(question,patterns))
        elif kind=="boolean":
            candidates.extend(_boolean_values(question,words))
        elif field in time_fields or field in date_fields:
            is_date=field in date_fields
            pattern,normalize,fields=(_DATE,_date,date_fields) if is_date else (_CLOCK,_clock,time_fields)
            candidates.extend(_explicit_temporal(question,words,pattern,normalize))
            role=_role(words)
            if role is not None:
                pairs=_temporal_pair(question,pattern,normalize)
                candidates.extend(pair[0 if role=="start" else 1] for pair in pairs)
                candidates.extend(_role_temporal(question,role,pattern,normalize))
                # An ordinary directed travel request's single "on DATE"
                # or "at TIME" following the destination describes the
                # departure/start, not an inferred arrival or deadline.
                # Require both explicit location roles and a unique clock
                # or date; no matching rule when another date/time exists.
                if (role=="start" and location_pair and len(fields)==1
                        and not candidates):
                    temporal=_unique(normalize(m[0]) for m in re.finditer(
                        r"(?<![\w:])"+pattern+r"(?![\w:])",question,re.I))
                    tail=r"\b"+re.escape(location_pair[1])+r"\s+(?:on|at)\s+("+pattern+r")(?![\w:])"
                    if len(temporal)==1 and (m:=re.search(tail,question,re.I)):
                        candidates.append(normalize(m[1]))
            elif len(fields)==1:
                # A single unique explicit temporal value can bind the
                # only unqualified date/time field, never a guessed zone.
                temporal=_unique(normalize(m[0]) for m in re.finditer(
                    r"(?<![\w:])"+pattern+r"(?![\w:])",question,re.I))
                if len(temporal)==1:
                    candidates.extend(temporal)
        if location_pair and field in location_roles:
            endpoint=location_pair[0 if location_roles[field]=="start" else 1]
            # A composite place/address is not automatically a city code
            # or a city-only value. Preserve ambiguity for the prior path.
            if not ({"city","town","airport","station"} & set(words) and re.search(r"[,()/]",endpoint)):
                candidates.append(endpoint)
        observed=_unique(candidates)
        if len(observed)>1:
            conflicts.append(field)
        elif observed:
            values[field]=observed[0]
    return ArgumentBindings(values,tuple(sorted(conflicts)))
