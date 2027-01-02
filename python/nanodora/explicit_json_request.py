# SPDX-License-Identifier: Apache-2.0
"""名前付き操作・完全なJSON引数・不足必須項目の独立検証。
A closed declaration is the only source of required roles. No tool execution,
coercion, implicit defaults, policy inference or guessed arguments.
"""
import json
import re
from .schema_contract import valid_value
from .tool_support import same_arguments

def _unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError("duplicate JSON key")
        d[k]=v
    return d

def _constant(_):
    raise ValueError("nonfinite JSON")

def _load(text):
    if not isinstance(text,str) or len(text)>20000:
        raise ValueError("invalid input length")
    return json.loads(text,object_pairs_hook=_unique,parse_constant=_constant)

def _request(question):
    if not isinstance(question,str) or len(question)>22000:
        return None
    q=question.strip()
    m=re.fullmatch(r"(?:(?:please|kindly)\s+)?(?:call|invoke|use|run)\s+(?:the\s+)?(?:tool\s+|function\s+)?([A-Za-z_][A-Za-z0-9_-]*)\s*(?:\(\s*(\{.*\})\s*\)|(?:with\s+(?:(?:the\s+)?(?:following\s+)?(?:arguments|parameters|inputs)\s*:\s*)?|using\s+)(\{.*\}))\s*[.!]?",q,re.I|re.S)
    if m:
        try:
            args=_load(m[2] or m[3])
        except (ValueError,TypeError,RecursionError):
            return None
        return (m[1],args) if type(args) is dict else None
    return None

def _missing(args,schema):
    # Complex root constraints may affect the required set; no conclusion
    # from this simple structural reader in such a case.
    if not isinstance(schema,dict) or schema.get("type") not in ("object","dict"):
        return None
    allowed={"type","properties","required","additionalProperties","title","description","$schema","$id"}
    if set(schema)-allowed:
        return None
    props,req=schema.get("properties"),schema.get("required",[])
    if not isinstance(props,dict) or not isinstance(req,list) or not all(isinstance(x,str) for x in req) or len(set(req))!=len(req):
        return None
    if set(req)-set(props) or set(args)-set(props):
        return None
    if not all(valid_value(v,props[k]) for k,v in args.items()):
        return None
    missing=tuple(sorted(set(req)-set(args)))
    if not missing or any(not isinstance(props[k],dict) or "default" in props[k] for k in missing):
        return None
    return missing

def _clarification(choice,missing):
    if not isinstance(choice,str) or len(choice)>350:
        return False
    raw=choice.strip().rstrip(".?!").strip()
    raw=re.sub(r"^(?:sorry[, ]+|please[, ]+)","",raw,flags=re.I)
    m=re.fullmatch(r"(?:what (?:is|are) (?:the )?(?:value|values) (?:of|for)|provide|specify|enter|tell me|i need|i require|please provide)\s+(.+?)(?:\s+(?:to proceed|before i can proceed))?",raw,re.I)
    if not m:
        return False
    names=tuple(sorted(x.strip().strip("'\"") for x in re.split(r"\s*(?:,|\band\b)\s*",m[1]) if x.strip()))
    return names==missing

def assess(question,choices,tools):
    req=_request(question)
    if req is None or req[0] not in tools or not 2<=len(choices)<=256 or len(set(choices))!=len(choices):
        return None
    name,args=req
    tool=tools[name]
    hits=[]
    if valid_value(args,tool.schema):
        for i,c in enumerate(choices):
            try:
                v=_load(c)
            except (ValueError,TypeError,RecursionError):
                continue
            if type(v) is dict and set(v)=={"name","arguments"} and v["name"]==name and valid_value(v["arguments"],tool.schema) and same_arguments(v["arguments"],args):
                hits.append(i)
        facts=(tool.source,"explicit-json-operation="+name,"argument-keys="+",".join(sorted(args)))
    else:
        missing=_missing(args,tool.schema)
        if missing is None:
            return None
        hits=[i for i,c in enumerate(choices) if _clarification(c,missing)]
        facts=(tool.source,"explicit-json-operation="+name,"missing-required="+",".join(missing))
    return (hits[0],facts) if len(hits)==1 else None
