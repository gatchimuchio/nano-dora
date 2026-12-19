"""Closed-inventory field-role analysis for explicit structured configuration.

A missing required field is not inferred merely because a proposed literal
is absent. Every other argument must be anchored to its own named role in
the request. No tool is executed, no credential value appears in evidence.
"""
from __future__ import annotations
import re
import json
from hashlib import sha256

from modules.evidence import Evidence
from . import proof as base

# Conventional field roles and spelling variants, independent of tools.
_ROLES = {
    "username": r"user\s*name|login name|user account|(?:login|user)\s+id",
    "password": r"pass\s*word|passphrase",
    "api_key": r"api[ _-]*key|access key|authentication key",
    "host": r"host(?:name|\s+address)?|server address|(?:server\s+)?ip(?:\s+address)?|located at|hosted at",
    "port": r"(?:network\s+)?port(?:\s+number)?",
    "database": r"database(?:\s+name)?|db\s+name",
    "nickname": r"nickname|alias|friendly name",
    "token": r"(?:authentication|access|security|bearer)\s+token",
    "client_id": r"client[ _-]*id(?:entifier)?",
    "client_secret": r"client[ _-]*secret",
}
_OPERATIONS = r"\b(?:add|create|configure|set up|register|include|connect to)\b"


def _roles(key):
    canonical=re.sub(r"(?<=[a-z0-9])(?=[A-Z])","_",key).lower()
    return _ROLES.get(canonical)


def _named(role, text):
    return bool(re.search(r"(?<!\w)(?:"+role+r")(?!\w)",text,re.I))


def _bound(question,role,value):
    # Require a literal immediately adjacent to its named role, with only
    # a narrow copula/linker vocabulary. Wrong values are not omissions.
    raw=str(value)
    if not raw or type(value) is bool:
        return False
    v=re.escape(raw)
    link=r"\s*(?:[:=]|(?:is|will be|as|of|at|to|named|called|value|number)\s+)*\s*"
    return bool(re.search(r"(?<!\w)(?:"+role+r")(?!\w)"+link+r"[\"']?"+v+r"[\"']?(?![\w.\-])",question,re.I)
                or re.search(r"(?<![\w.\-])[\"']?"+v+r"[\"']?\s+(?:as\s+(?:the\s+)?)?(?:"+role+r")(?!\w)",question,re.I))


def _read(question,choices,materials,kind):
    if kind!="choice" or len(choices)!=4 or len(set(choices))!=4 or not isinstance(question,str):
        return None
    if not re.search(_OPERATIONS,question,re.I) or base._NEGATED.search(question):
        return None
    calls=[(i,base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith("{")]
    if len(calls)!=1:
        return None
    ci,call=calls[0]
    if not call or set(call)!={"name","arguments"} or not isinstance(call["arguments"],dict):
        return None
    declarations={}
    for material in materials:
        t=base._load_object(material.get("本文",""))
        if not t or not isinstance(t.get("name"),str) or t["name"] in declarations or not base._valid_schema(t.get("parameters")):
            return None
        declarations[t["name"]]=t
    tool=declarations.get(call["name"])
    if not tool:
        return None
    args=call["arguments"]
    schema=tool["parameters"]
    props=schema["properties"]
    required=set(schema.get("required",[]))
    if not required or set(args)-set(props) or any(not base._type_ok(v,props[k]) for k,v in args.items()):
        return None
    # A configuration request must name the declared object and action.
    # Reject unrelated similarly named operations or ambiguous declarations.
    topics=(base._parts(tool["name"]+" "+str(tool.get("description","")))&base._parts(question))-base._FILLER-{"add","create","new","server","configuration","configure","set"}
    if not topics or not re.search(_OPERATIONS,str(tool.get("description",""))+" "+tool["name"].replace("_"," "),re.I):
        return None
    if any(not _roles(k) for k in set(args)|required):
        return None
    missing=[]
    fulfilled=[]
    for k in sorted(required|set(args)):
        role=_roles(k)
        if k in args and _bound(question,role,args[k]):
            fulfilled.append(k)
            continue
        # Allow a declared optional default, but never invent a required
        # value or conflate "authentication details ready" with a value.
        if k not in required and k in args and props[k].get("default",object())==args[k] and not _named(role,question):
            continue
        if k not in required:
            return None
        if k in args and base._grounded(question,args[k]):
            return None
        if _named(role,question) or "default" in props[k]:
            return None
        # Numeric connectivity settings can have protocol-level defaults.
        # This identity reader cannot prove that clarification is necessary
        # without an independent protocol/default observation.
        if props[k].get("type") != "string" or k == "port":
            return None
        missing.append(k)
    if len(missing)!=1 or not fulfilled:
        return None
    k=missing[0]
    role=_roles(k)
    responses=[]
    for i,c in enumerate(choices):
        if i==ci or base._REFUSE.search(c.casefold()) or not base._REQUEST.search(c.casefold()):
            continue
        if not _named(role,c):
            continue
        # Do not treat a compound request for an already known value as
        # the missing-field clarification.
        if any(_named(_roles(j),c) for j in fulfilled if j in required):
            continue
        responses.append(i)
    if len(responses)!=1:
        return None
    return responses[0],("required-role="+k,"bound-roles="+",".join(fulfilled),"named-configuration","no-value-for-required-role")


def propose(question,choices,materials,kind):
    r=_read(question,choices,materials,kind)
    if r is None:
        return None
    i,facts=r
    digest=sha256(json.dumps([question,sorted(choices),choices[i], sorted(x["本文"] for x in materials)],ensure_ascii=False).encode()).hexdigest()
    return Evidence(i,"when2call.required-configuration-role",(*facts,"input-sha256="+digest))


def verify(question,choices,materials,kind,proof):
    return (isinstance(proof,Evidence) and propose(question,choices,materials,kind)==proof and
            propose(question,choices[::-1],materials,kind)==Evidence(len(choices)-1-proof.index,proof.rule,proof.facts))
