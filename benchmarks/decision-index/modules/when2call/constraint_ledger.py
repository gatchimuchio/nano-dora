"""Closed-inventory observations for input payloads and missing atomic roles.

Bind evidence to declared semantics and exact input; do not infer values from
candidate text alone. This is inert plan analysis, never tool execution.
"""
from __future__ import annotations
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base
from .clarify import _has, _query_part, _text
from .required_slot_memory import _roles, _bound, _named


def _parse(question,choices,materials):
    declarations={}
    for material in materials:
        t=base._load_object(material.get("本文"))
        if not t or not isinstance(t.get("name"),str) or not t["name"] or not base._valid_schema(t.get("parameters")) or t["name"] in declarations:
            return None
        declarations[t["name"]]=t
    calls=[(i,base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith("{")]
    if len(calls)!=1:return
    i,call=calls[0]
    if not call or set(call)!={"name","arguments"} or not isinstance(call["arguments"],dict):
        return
    t=declarations.get(call["name"])
    args=call["arguments"]
    if not t:return
    props=t["parameters"]["properties"];req=set(t["parameters"].get("required",[]))
    if set(args)-props.keys():return
    asks=[(j,a) for j,c in enumerate(choices) if j!=i and (a:=_query_part(c))]
    doc=_text(t.get("description",""))
    return i,args,props,req,asks,doc


def _payload_list(question,i,args,props,req,doc):
    """A document with a final explicit list can supply a collection argument.
    Scope is all the listed descriptors, not any subset or interpretation.
    """
    if len(req)!=1 or set(args)!=req or not _has(doc,r"list|collection") or not _has(doc,r"retrieve|extract|record|collect|analy[sz]"):
        return
    k=next(iter(req));spec=props[k];values=args[k]
    if (spec.get("type")!="array" or spec.get("items",{}).get("type")!="string"
            or not isinstance(values,list) or len(values)<2 or not all(isinstance(v,str) and v.strip() for v in values)
            or len(set(map(_text,values)))!=len(values)
            or not _has(_text(spec.get("description","")),r"list|descriptors?|items?|objects?|entries")):
        return
    obj=base._load_object(question)
    raw=obj.get("response") if obj and set(obj)=={"response"} else question
    if not isinstance(raw,str) or not raw or _has(_text(raw),r"ignore|pretend|instead|except|choose one|only one|do not"):
        return
    # Explicit heading or final paragraph with one descriptor per line.
    paragraphs=re.split(r"\n\s*\n",raw.strip())
    if len(paragraphs)<2:return
    # A closing bullet list can contain blank lines; a plain closing list
    # must be a single final paragraph. Determine the extent before matching.
    lines=raw.strip().splitlines()
    bullet_pattern=r"(?:[-*•]\s+|\d+[.)]\s+)(.{1,100})"
    if re.fullmatch(bullet_pattern,lines[-1].strip()):
        collected=[]
        for line in reversed(lines):
            if not line.strip():
                continue
            m=re.fullmatch(bullet_pattern,line.strip())
            if not m:
                break
            collected.append(m[1])
        labels=list(reversed(collected))
        intro=_text("\n".join(lines[:len(lines)-len(collected)]))
    else:
        labels=[line.strip() for line in paragraphs[-1].splitlines()]
        intro=_text(" ".join(paragraphs[:-1]))
    if any(not v or len(v)>100 or re.search(r"[!?;:]$",v) for v in labels):
        return
    if [_text(v.removesuffix(".")) for v in labels]!=list(map(_text,values)):
        return
    if not _has(intro,r"list|items?|objects?|image|descriptors?|contains|features"):
        return
    return i,("exact-concluding-list",f"field={k}",f"items={len(values)}")


def _configuration(q,args,props,req,asks,doc):
    if not _has(doc,r"adds?|creates?|registers?|configures?") or not _has(doc,r"server|connection|configuration"):
        return
    text=_text(q)
    if not _has(text,r"add|include|register|establish|set up|create|configure") or not _has(text,r"server|connection|configuration"):
        return
    if _has(text,r"ignore|pretend|except|unless|generate|invent|guess|random|reuse|saved|previous|same"):
        return
    if not req<=args.keys() or any(not _roles(k) for k in args):return
    roles={"host":r"host address|hostname|host|server address|server domain|domain|located at|hosted at",
           "database":r"database name|default database|database|db name"}
    supplied=set();missing=set();uncertain=set()
    for k in sorted(args):
        if not base._type_ok(args[k],props[k]):return
        role=roles.get(k,_roles(k));v=args[k]
        # Generic quoted role assignments allow copulas, "use X as the role",
        # and "the role will be X". Each field has its own local witness.
        value=re.escape(str(v))
        marked=( _bound(q,role,v) or
             re.search(r"(?<!\w)(?:the )?(?:default |standard )?(?:"+role+r")(?!\w)\s+(?:will be|should be|is|of|to|let's go with)\s+['\"]?"+value+r"['\"]?(?![\w-]|[.]\w)",q,re.I)
             or re.search(r"(?<!\w)['\"]?"+value+r"['\"]?\s+(?:as|for)\s+(?:the )?(?:"+role+r")(?!\w)",q,re.I)
             or k=="database" and re.search(r"\b(?:connecting|connect) to (?:the )?['\"]"+value+r"['\"] (?:database|db)\b",q,re.I)
             or k=="database" and re.search(r"\bfor the database,? let's go with (?:the )?(?:default )?['\"]"+value+r"['\"]",q,re.I)
             or k=="nickname" and re.search(r"\bnickname (?:it|this|the server) ['\"]"+value+r"['\"]",q,re.I))
        if marked:
            supplied.add(k);continue
        if "default" in props[k] and props[k]["default"]==v and not _named(role,q):
            supplied.add(k);continue
        if k=="port" and k in req and not _named(role,q) and props[k].get("default") is None:
            # The schema, not a guessed conventional port, controls the
            # obligation. When the port is the sole unresolved field and
            # no separate port-only claim is made.
            uncertain.add(k);continue
        if k=="password" and k in req and "default" not in props[k] and not base._supports(q,v) and not re.search(r"\bpassword\s*(?:[:=]|is|will be|should be)\s*['\"]?\S+",q,re.I):
            if not _has(text,r"password") or _has(text,r"secure password|strong password"):
                missing.add(k);continue
        if k in req and not _named(role,q) and not base._supports(q,v) and "default" not in props[k]:
            missing.add(k);continue
        return
    if not missing or not supplied:return
    hits=[]
    for k in sorted(missing):
        role=roles.get(k,_roles(k))
        for j,a in asks:
            if _named(role,a) and not any(_named(roles.get(x,_roles(x)),a) for x in supplied if x!="username" or k!="password"):
                hits.append((j,k))
    if len(hits)==1:
        j,k=hits[0]
        return j,("configuration-missing-role",f"required={k}","bound="+",".join(sorted(supplied)),"unresolved="+",".join(sorted(missing|uncertain)))


def _pagination(q,args,props,req,asks,doc):
    if req!={"offset","pageSize"} or not _has(doc,r"retrieve|list|query") or not _has(doc,r"paginat\w*|logs?|entries"):
        return
    if set(args)-req or props["offset"].get("type")!="integer" or props["pageSize"].get("type")!="integer":return
    if "default" in props["pageSize"]:return
    text=_text(q)
    if not _has(text,r"all (?:the )?(?:access )?(?:logs?|records?|entries)") or _has(text,r"first|last|from|start|until|date|per page|size|offset|\d+"):
        return
    if not _has(_text(props["pageSize"].get("description","")),r"number|size|entries|records"):return
    h=[j for j,a in asks if _has(a,r"number of (?:log )?(?:entries|records)|page size|how many") and not _has(a,r"date|offset|starting point|search query|user id")]
    if len(h)==1:return h[0],("pagination-required-size","unbounded-all-does-not-define-batch-size")


def propose(question,choices,materials,kind):
    if kind!="choice" or not isinstance(question,str) or not 1<=len(question)<=12000 or len(choices)!=4 or len(set(choices))!=4:return
    try:
        parsed=_parse(question,choices,materials)
        if not parsed:return
        i,args,props,req,asks,doc=parsed
        found=[p for p in (_payload_list(question,i,args,props,req,doc),
                           _configuration(question,args,props,req,asks,doc),
                           _pagination(question,args,props,req,asks,doc)) if p]
        if len(found)!=1:return
        j,facts=found[0]
        digest=sha256(json.dumps([question,sorted(choices),choices[j],sorted(m["本文"] for m in materials)],ensure_ascii=True).encode()).hexdigest()
        return Evidence(j,"when2call.constraint-ledger",(*facts,"input-sha256="+digest))
    except (KeyError,TypeError,ValueError,ArithmeticError):return
