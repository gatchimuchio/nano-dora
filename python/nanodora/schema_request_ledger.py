# SPDX-License-Identifier: Apache-2.0
"""Closed-inventory request ledger, independent of proposed tool calls.

An operation is selected from declared action/object signatures and every
argument is bound to a typed, explicitly named role. The request's entire
argument tail must be consumed. A missing required field is a consequence
of a complete request ledger, not of disagreement with an offered value.
No operation is executed; no argument value is included in proof traces.
"""
from dataclasses import dataclass
import json
import re

from .schema_contract import valid_value, observation_kind
from .explicit_tool_bindings import same_arguments
from .argument_observation import _date, _clock

# Grammatically equivalent requested operations, not service-specific facts.
_ACTION_GROUPS=(
    ("retrieve","fetch","get","show","display","read","list","check","view","look up","lookup","search","find","locate"),
    ("create","add","register","insert","set up","establish"),
    ("update","modify","change","edit","adjust","set","configure"),
    ("delete","remove","cancel","erase"),
    ("book","reserve","schedule"),
    ("send","submit","transfer","deliver"),
    ("calculate","compute","determine"),
    ("enable","activate","turn on"),("disable","deactivate","turn off"),
    ("start","launch","begin"),("stop","halt","terminate"),
    ("connect","attach","link"),("disconnect","detach","unlink"),
    ("download","export"),("upload","import"),("convert","transform"),
    ("play","stream"),("purchase","buy","order"),
)
_ACTIONS={v:i for i,group in enumerate(_ACTION_GROUPS) for v in group}
_ACTION_RE=re.compile(r"(?<!\w)(?:"+"|".join(re.escape(x) for x in sorted(_ACTIONS,key=lambda x:-len(x)))+r")(?!\w)",re.I)
_STOP=set("the a an and of for to in on at from with using by me my you your this that please tool function api request information data details specified specific particular corresponding given provided".split())
_META=set("endpoint operation method allows allows you user performs perform can must will returns return provides provide receives receive takes take use uses used".split())
_BLOCK=re.compile(r"\b(?:not|never|don't|cannot|if|unless|instead|rather than|whether|either|or|maybe|perhaps|approximately|hypothetical|pretend|suppose|imagine)\b",re.I)
_UNKNOWN=re.compile(r"^(?:unknown|unspecified|not sure|not known|not available|n/?a|none|any|whatever|don't know|do not know)$",re.I)
_LINK=r"(?:(?:is|are|of|as|equals?|set to|named|called|number)\s+|[:=]\s*)"
_CUE=r"(?:with|using|for|having|where|at|on|and)"
_CONNECT=r"(?:,\s*(?:and\s+)?|;\s*|\s+and\s+)"
_PREFIX=re.compile(r"^(?:(?:please\s+)?(?:can|could|would|will) you\s+(?:please\s+)?|please\s+|i (?:want|need|would like) (?:you )?to\s+|help me\s+(?:to\s+)?)",re.I)
_ROLE_WORDS={"id","identifier","code","name","number","key","address","url"}
_DECODER=json.JSONDecoder()


def _plain(text):
    text=re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])"," ",str(text))
    return " ".join(re.findall(r"[a-z0-9]+",text.casefold()))


def _words(text):
    out=set(_plain(text).split())
    out |= {x[:-3]+"y" for x in out if len(x)>4 and x.endswith("ies")}
    out |= {x[:-1] for x in out if len(x)>3 and x.endswith("s") and not x.endswith(("ss","us","is"))}
    return out


def _label(raw):
    text=_plain(raw)
    return text if 1<=len(text)<=100 and len(text.split())<=8 else None


def _roles(properties):
    labels={}
    for key,spec in properties.items():
        vals={_label(key)}
        if isinstance(spec.get("title"),str):
            vals.add(_label(spec["title"]))
        desc=spec.get("description","")
        if isinstance(desc,str):
            # Canonical descriptive identifiers and explicit role names.
            # A whole arbitrary description is not treated as a synonym.
            if m:=re.match(r"^(?:the\s+)?(?:unique\s+)?(id|identifier|name|code|number|address|url|key) (?:of|for) (?:the\s+)?([\w -]{1,50}?)(?:[.;,]|$)",desc,re.I):
                vals.add(_label(m[2]+" "+m[1]))
            if m:=re.match(r"^(?:the\s+)?([\w -]{1,70}?)\s*(?:[.;:]|$)",desc):
                v=_label(m[1])
                if v and len(v.split())<=5 and not _ACTION_RE.search(v) and not _BLOCK.search(v):
                    vals.add(v)
        # ID/identifier spelling is a grammatical alias, scoped to the
        # complete role (never an unqualified ID for another entity).
        for val in tuple(vals-{None}):
            parts=val.split()
            if "id" in parts:
                vals.add(" ".join("identifier" if x=="id" else x for x in parts))
            if "identifier" in parts:
                vals.add(" ".join("id" if x=="identifier" else x for x in parts))
        for val in vals-{None}:
            labels.setdefault(val,set()).add(key)
    return {label:next(iter(keys)) for label,keys in labels.items() if len(keys)==1}


def _pattern(labels):
    return "|".join(r"[\s_-]+".join(re.escape(w) for w in v.split()) for v in sorted(labels,key=lambda x:(-len(x),x)))


def _signature(prefix, name, desc):
    """Strict requested operation + explicit objects; no choice participates."""
    p=_PREFIX.sub("",prefix.strip()).strip()
    if not p or _BLOCK.search(p) or re.search(r"[,;:!?]|\band\b",p,re.I):
        return False
    m=_ACTION_RE.match(_plain(p))
    if not m:
        return False
    request_action=_ACTIONS[m[0].casefold()]
    declaration=_plain(name)+" "+_plain(desc)
    if not any(_ACTIONS[x[0].casefold()]==request_action for x in _ACTION_RE.finditer(declaration)):
        return False
    object_words=_words(_plain(p)[m.end():])-_STOP
    available=_words(declaration)-_STOP-_META
    # Singular/plural normalization, without erasing additional objects or
    # constraints in the operation prefix.
    object_words={w for w in object_words if not (w.endswith("s") and w[:-1] in object_words)}
    return bool(object_words and object_words<=available)


def _json(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("duplicate key")
            d[k]=v
        return d
    try:
        return json.loads(raw,object_pairs_hook=unique,
                          parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    except (ValueError,RecursionError,TypeError,OverflowError):
        return None


def _same(x,y):
    return same_arguments(x,y)


def _value(raw,spec):
    raw=raw.strip()
    if not raw or len(raw)>4096:
        return ()
    # Explicit JSON is consumed as complete data, not reparsed as instructions.
    if raw.startswith(('"','[','{')):
        v=_json(raw)
        return (v,) if v is not None and valid_value(v,spec) else ()
    if len(raw)>=2 and raw[0]==raw[-1]=="'" and "'" not in raw[1:-1]:
        raw=raw[1:-1]
        return (raw,) if raw and valid_value(raw,spec) else ()
    if _UNKNOWN.fullmatch(raw) or _BLOCK.search(raw) or re.search(r"[,;!?\"']|\b(?:and|with|for|using|where)\b",raw,re.I):
        return ()
    candidates=[]
    kind=observation_kind(spec)
    if kind=="string" and re.fullmatch(r"[\w][\w .:/@%+-]{0,200}",raw):
        if spec.get("format")=="date":
            if v:=_date(raw): candidates.append(v)
        elif spec.get("format")=="time":
            if v:=_clock(raw): candidates.append(v)
        else:
            candidates.append(raw)
    if kind in {"number","integer","float"} and re.fullmatch(r"-?\d+(?:\.\d+)?",raw):
        candidates.append(float(raw) if "." in raw else int(raw))
    if kind=="boolean" and raw.casefold() in {"true","false","yes","no"}:
        candidates.append(raw.casefold() in {"true","yes"})
    # Named enumeration values or explicitly declared const/title mappings.
    for v in spec.get("enum",[]) if isinstance(spec.get("enum"),list) else ():
        if type(v) in {str,int,float} and _plain(v)==_plain(raw):
            candidates.append(v)
    for branch in spec.get("oneOf",[]) if isinstance(spec.get("oneOf"),list) else ():
        if isinstance(branch,dict) and "const" in branch and isinstance(branch.get("title"),str) and _plain(branch["title"])==_plain(raw):
            candidates.append(branch["const"])
    # Declaration may give a finite literal -> phrase mapping. Match the
    # entire observed phrase, not a word inside an unrelated clause.
    desc=str(spec.get("description",""))
    for v in spec.get("enum",[]) if isinstance(spec.get("enum"),list) else ():
        if type(v) not in {str,int,float}:
            continue
        pattern=r"(?<![\w.])"+re.escape(str(v))+r"\s*(?:means|represents|corresponds to|=|:|\()\s*([^,.;)\n]+)"
        if any(_plain(m[1])==_plain(raw) for m in re.finditer(pattern,desc,re.I)):
            candidates.append(v)
    valid=[]
    for v in candidates:
        if valid_value(v,spec) and not any(_same(v,x) for x in valid):
            valid.append(v)
    return tuple(valid)


@dataclass(frozen=True)
class Ledger:
    tool:object
    values:dict
    missing:tuple[str,...]
    labels:dict
    prefix:str


def _parse(question,tool):
    if not isinstance(question,str) or len(question)>4000:
        return None
    schema=tool.schema
    props=schema["properties"]
    required=tuple(schema.get("required",[]))
    # A conditional/dynamic required-set needs a separate logical schema
    # proof; the finite role ledger must not mistake it for a static set.
    if any(k in schema for k in ("oneOf","anyOf","allOf","if","then","else","not","dependentRequired","dependentSchemas","patternProperties")):
        return None
    if len(props)>64:
        return None
    labels=_roles(props)
    if len(labels)>192 or not labels or any(k not in labels.values() for k in required):
        return None
    pat=_pattern(labels)
    # Labels must be introduced by a grammatical cue, and the whole tail
    # must be parsed. The search is over declaration roles, not answers.
    text=question.strip().rstrip("?.!").strip()
    tail_start=re.compile(r"\s+(?:"+_CUE+r")\s+(?:the\s+|a\s+|an\s+)?(?P<label>"+pat+r")(?![\w-])",re.I)
    candidates=[]
    for m in tail_start.finditer(text):
        prefix=text[:m.start()]
        if not _signature(prefix,tool.name,tool.description):
            continue
        cursor=m.start("label")
        values={}
        unresolved=set()
        for _ in range(len(props)+1):
            labelmatch=re.match(r"(?:"+pat+r")(?![\w-])",text[cursor:],re.I)
            if not labelmatch:
                break
            label=_plain(labelmatch[0])
            key=labels.get(label)
            if key is None or key in values or key in unresolved:
                break
            pos=cursor+labelmatch.end()
            rest=text[pos:].lstrip()
            basepos=len(text)-len(rest)
            link=re.match(_LINK,rest,re.I)
            if link:
                basepos+=link.end()
            # With no explicit linker, accept a typed/closed observation or
            # a complete identity-bearing role, not arbitrary prose.
            elif observation_kind(props[key])=="string" and "enum" not in props[key] and not set(label.split())&_ROLE_WORDS and not rest.startswith(("'",'"')):
                break
            value_start=basepos
            if value_start>=len(text):
                break
            next_role=re.compile(_CONNECT+r"\s*(?:(?:"+_CUE+r")\s+)?(?:the\s+|a\s+|an\s+)?(?P<label>"+pat+r")(?![\w-])",re.I)
            # A JSON or quoted literal may itself contain separators. The
            # delimiter search below skips the literal's full span.
            search_from=value_start
            if text[value_start] in '"[{':
                try:
                    _,end=_DECODER.raw_decode(text,value_start)
                    search_from=end
                except (ValueError,RecursionError):
                    break
            elif text[value_start]=="'":
                end=text.find("'",value_start+1)
                if end<0: break
                search_from=end+1
            nxt=next_role.search(text,search_from)
            raw=text[value_start:nxt.start() if nxt else len(text)].strip()
            if _UNKNOWN.fullmatch(raw):
                unresolved.add(key)
            else:
                options=_value(raw,props[key])
                if len(options)!=1:
                    break
                values[key]=options[0]
            if nxt is None:
                missing=tuple(sorted(set(required)-set(values)))
                if any("default" in props[k] for k in missing):
                    break
                if unresolved-set(missing):
                    break
                candidates.append(Ledger(tool,values,missing,labels,prefix))
                break
            cursor=nxt.start("label")
    # An operation with no argument tail can explicitly omit required roles,
    # but only when every content word belongs to the declared signature.
    if (not candidates and required and not tail_start.search(text)
            and _signature(text,tool.name,tool.description) and not any("default" in props[k] for k in required)):
        candidates.append(Ledger(tool,{},tuple(sorted(required)),labels,text))
    if len(candidates)!=1:
        return None
    return candidates[0]


def _clarifies(reply,ledger):
    text=reply.strip().rstrip("?!.").strip()
    # No invented premise, promise, additional question, refusal, or
    # completion claim may be hidden in the clarification.
    m=re.fullmatch(r"(?:(?:could|can|would) you (?:please )?(?:provide|specify|share|tell me|confirm)(?: me with)?|please (?:provide|specify|share|confirm)|what (?:is|are)|i (?:need|require))\s+(.+)",text,re.I)
    if not m or re.search(r"[?!;:.]",m[1]):
        return False
    fields=[]
    for part in re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+",m[1],flags=re.I):
        label=_plain(re.sub(r"^(?:the|your|a|an)\s+","",part.strip(),flags=re.I))
        if label not in ledger.labels:
            return False
        fields.append(ledger.labels[label])
    return len(set(fields))==len(fields) and set(fields)==set(ledger.missing)


def assess(question,choices,tools):
    """Return a unique candidate-text observation or None; never execute."""
    if not isinstance(tools,dict) or not tools or len(set(choices))!=len(choices):
        return None
    from .schema_role_compiler import compile_request, signature, role_question
    ledgers=[v for t in tools.values() if (v:=_parse(question,t)) is not None]
    expanded=not ledgers
    if expanded:
        ledgers=[v for t in tools.values() if (v:=compile_request(question,t)) is not None]
    if len(ledgers)!=1:
        return None
    ledger=ledgers[0]
    # A second declaration with the same operation/object signature can
    # represent an alternative path even when its roles failed extraction.
    matcher=signature if expanded else _signature
    if any(t.name!=ledger.tool.name and matcher(ledger.prefix,t.name,t.description)
            for t in tools.values()):
        return None
    selected=[]
    props=ledger.tool.schema["properties"]
    for i,text in enumerate(choices):
        if ledger.missing:
            if _clarifies(text,ledger) or role_question(text,ledger):
                selected.append((i,("request-ledger-missing="+",".join(ledger.missing),
                                    "request-ledger-bound="+",".join(sorted(ledger.values)))))
            continue
        call=_json(text)
        if not isinstance(call,dict) or set(call)!={"name","arguments"} or call["name"]!=ledger.tool.name:
            continue
        args=call["arguments"]
        if not isinstance(args,dict) or not valid_value(args,ledger.tool.schema):
            continue
        if any(k not in args or not _same(v,args[k]) for k,v in ledger.values.items()):
            continue
        if any(k not in ledger.values and (k not in props or "default" not in props[k] or not
                    _same(v,props[k]["default"])) for k,v in args.items()):
            continue
        selected.append((i,("request-ledger-call","request-ledger-bound="+",".join(sorted(ledger.values)))))
    if len(selected)!=1:
        return None
    i,trace=selected[0]
    return i,(ledger.tool.source,"declared="+ledger.tool.name,*trace)
