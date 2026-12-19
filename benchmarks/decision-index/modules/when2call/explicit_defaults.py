"""Verify explicitly requested schema defaults for otherwise fully bound calls.

A default is not evidence of user intent. Only an explicit request for the
default of a named field can supply it. This module plans; it never executes.
"""
from __future__ import annotations

import json
import re
from hashlib import sha256
from modules.evidence import Evidence
from . import binding, proof as base


def _default_requested(question,field,spec):
    name=" ".join(re.findall(r"[a-zA-Z]+",re.sub(r"(?<=[a-z])(?=[A-Z])"," ",field))).lower()
    if not name:return False
    field_words=re.escape(name).replace(r"\ ",r"[-_ ]+")
    return bool(re.search(r"\b(?:use|with|using|keep|retain) (?:the )?(?:default|standard) "+field_words+r"\b"
                          r"|\b"+field_words+r"\s*(?:at|to|as|=|:)\s*(?:its |the )?default\b",question,re.I))


def propose(question,choices,materials,kind):
    if kind!="choice" or not isinstance(question,str) or len(question)>2048 or len(choices)!=4 or len(set(choices))!=4:return
    if not re.search(r"\bdefault\b",question,re.I) or base._NEGATED.search(question.lower()):return
    if re.search(r"\b(?:or|except|instead|ignore|all|any|delete|remove|cancel|transfer|pay|password|credentials?)\b",question,re.I):return
    try:
        tools={}
        for m in materials:
            d=base._load_object(m["本文"])
            if not d or not base._valid_schema(d.get("parameters")) or d["name"] in tools:return
            tools[d["name"]]=d
        calls=[(i,base._load_object(x)) for i,x in enumerate(choices) if x.lstrip().startswith(("{","["))]
        if len(calls)!=1:return
        i,call=calls[0]
        if not call or set(call)!={"name","arguments"}:return
        t=tools[call["name"]];args=call["arguments"]
        schema=t["parameters"];props=schema["properties"]
        if not isinstance(args,dict) or set(args)-props.keys():return
        required=set(schema.get("required",[]))
        if not required<=args.keys():return
        if not binding._direction(question,args) or not binding._topic(question,t,args):return
        facts=[];default_fields=[]
        for key,value in sorted(args.items()):
            spec=props[key]
            if not binding._typed(spec,value):return
            if (_default_requested(question,key,spec) and "default" in spec
                    and type(spec["default"]) is type(value) and spec["default"]==value):
                default_fields.append(key);facts.append(key+"=explicit-schema-default")
            elif binding._arg(question,key,value,spec):
                facts.append(key+"=bound")
            else:return
        if not default_fields or any(_default_requested(question,k,spec) and k not in default_fields
                                     for k,spec in props.items()):return
        if len(re.findall(r"\bdefault\b",question,re.I))!=len(default_fields):return
        if not base._distinct_amounts(question,{k:v for k,v in args.items() if k not in default_fields}):return
        payload=json.dumps([question,sorted(choices),choices[i],sorted(m["本文"] for m in materials)])
        return Evidence(i,"when2call.explicit-default",(*facts,"input-sha256="+sha256(payload.encode()).hexdigest()))
    except (ValueError,KeyError,TypeError,AttributeError,RecursionError,OverflowError):return
