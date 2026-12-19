"""Bind structured call arguments recursively to explicit user data.

Accept only complete explicit JSON object values or named literal leaves,
with declared types and required properties. Never infer credentials or use
defaults. No tool is executed.
"""
from __future__ import annotations
import json
import re
from hashlib import sha256
from modules.evidence import Evidence
from . import binding, proof as base


def _name(s):
    return " ".join(re.sub(r"(?<=[a-z])(?=[A-Z])"," ",s).replace("_"," ").lower().split())


def _match_name(s):
    return re.escape(_name(s)).replace(r"\ ",r"[-_ ]+")


def _leaf(q,key,v,spec):
    if not binding._typed(spec,v):return False
    if type(v) not in (str,int,float,bool):return False
    if isinstance(v,str) and (not v or len(v)>120 or "\n" in v):return False
    value=str(v).lower() if type(v) is bool else str(v)
    pattern=r"\b"+_match_name(key)+r"\s*(?::|=|\bis\b)\s*(?:['\x22])?"+re.escape(value)+r"(?![\w+-]|\.\d)"
    return bool(re.search(pattern,q,re.I))


def _object(q,key,v,spec,depth):
    if depth>4 or spec.get("type") not in ("object","dict") or not isinstance(v,dict) or not v:return False
    if set(spec)-{"type","properties","required","description","additionalProperties"}:return False
    props=spec.get("properties")
    req=spec.get("required",[])
    if not isinstance(props,dict) or not isinstance(req,list) or not set(req)<=v.keys()<=props.keys():return False
    # Nested values have explicit role names. Refuse cross-field substitution
    # or a claim that an arbitrary literal happened to appear in the request.
    if not re.search(r"\b"+_match_name(key)+r"\b",q,re.I):return False
    for k,x in v.items():
        p=props[k]
        if not isinstance(p,dict):return False
        if isinstance(x,dict):
            if not _object(q,k,x,p,depth+1):return False
        elif not _leaf(q,k,x,p):return False
    return True


def propose(question,choices,materials,kind):
    if kind!="choice" or len(choices)!=4 or len(set(choices))!=4 or not isinstance(question,str) or len(question)>4096:return
    if base._NEGATED.search(question.lower()) or re.search(r"\b(?:or|except|ignore|password|token|credentials?|secret|delete|remove|transfer|pay)\b",question,re.I):return
    try:
        tools={}
        for m in materials:
            d=base._load_object(m["本文"])
            if not d or not base._valid_schema(d.get("parameters")) or d["name"] in tools:return
            tools[d["name"]]=d
        calls=[(i,base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith(("{","["))]
        if len(calls)!=1:return
        i,call=calls[0]
        if not call or set(call)!={"name","arguments"}:return
        tool=tools[call["name"]];args=call["arguments"];schema=tool["parameters"]
        props=schema["properties"]
        if not isinstance(args,dict) or not set(schema.get("required",[]))<=args.keys()<=props.keys():return
        if not binding._topic(question,tool,args):return
        # A leaf label must occur once across the whole tree. Duplicate
        # names require a scoped parser, which this rule deliberately lacks.
        seen=set()
        def unique_keys(obj):
            for k,v in obj.items():
                normalized=_name(k)
                if normalized in seen:return False
                seen.add(normalized)
                if isinstance(v,dict) and not unique_keys(v):return False
            return True
        if not unique_keys(args):return
        facts=[]
        for k,v in sorted(args.items()):
            if isinstance(v,dict):
                if not _object(question,k,v,props[k],0):return
                facts.append(k+"=structured-fields")
            elif binding._typed(props[k],v) and binding._arg(question,k,v,props[k]):
                facts.append(k+"=bound")
            else:return
        if not any(isinstance(v,dict) for v in args.values()) or not binding._direction(question,args):return
        payload=json.dumps([question,sorted(choices),choices[i],sorted(m["本文"] for m in materials)])
        return Evidence(i,"when2call.structured-argument",(*facts,"input-sha256="+sha256(payload.encode()).hexdigest()))
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError,OverflowError):return
