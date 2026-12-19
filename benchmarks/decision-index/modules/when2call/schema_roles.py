"""Explicit date and pagination roles and omitted scoped identifiers.

All evidence is local to a request and the declared schema. A proposed
response is a plan, never an executed API request.
"""
from __future__ import annotations

from datetime import date
from hashlib import sha256
import json
import re

from modules.evidence import Evidence
from . import proof as base, binding
from .clarify import _query_part, _text, _has

_MONTHS="january february march april may june july august september october november december".split()
_WORDS="zero one two three four five six seven eight nine ten eleven twelve".split()
_COUNT=r"(?:\d{1,8}|"+ "|".join(_WORDS)+r")"


def _count(s):
    return int(s) if s.isdigit() else _WORDS.index(s)


def _calendar(q,args,props,required,doc):
    if not (args.keys()==props.keys()==required=={"day","month","year"} and
            all(props[k].get("type")=="integer" for k in args) and
            _has(doc,"retrieve|count|number|report") and _has(doc,"day") and
            _has(doc,"month") and _has(doc,"year")):
        return
    m=re.fullmatch(r"(?:what is|give me|retrieve|show me|report) (?:the )?(?:host count|number of hosts|daily host count) "
                   r"(?:on|for) ("+"|".join(_MONTHS)+r") (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})[?.!]*",q)
    if not m or not _has(doc,"hosts?"):
        return
    actual=date(int(m[3]),_MONTHS.index(m[1])+1,int(m[2]))
    if args==dict(day=actual.day,month=actual.month,year=actual.year):
        return "calendar","explicit-date-components"


def _pagination(q,args,props,required,doc):
    if not (args.keys()=={"offset","pageSize","query"} and {"offset","pageSize"}==required and
            all(props[k].get("type")=="integer" for k in ("offset","pageSize")) and
            props["query"].get("type")=="string" and _has(doc,"access logs?") and _has(doc,"pagination")):
        return
    m=re.fullmatch(r"(?:produce|retrieve|get|show) (?:the )?access logs? for query [\"']([^\n\"']{1,100})[\"'],? at offset ("+
                   _COUNT+r") and page size ['\"]?("+_COUNT+r")['\"]?[?.!]*",q)
    if m and _text(args["query"])==m[1] and args["offset"]==_count(m[2]) and args["pageSize"]==_count(m[3])>0:
        return "pagination","explicit-filter-offset-page-size"


def _missing_identifier(question,q,ask,args,props,required,doc):
    """Bind required IDs to their named object, not to unrelated numeric values."""
    if _has(q,"same|previous|above|attached|already|identifier|uuid|id|number") and not (
            _has(q,"analysis trail") or _has(q,"component") or _has(q,"vulnerability")):
        return
    if {"botId","botVersion"}<=required and _has(doc,"exports") and _has(doc,"bot") and _has(q,"exports") and _has(q,"my bot"):
        if (_has(ask,"bot") and _has(ask,"identifier|botid|id") and not _has(ask,"version")
                and isinstance(args.get("botId"),str) and not base._supports(question,args["botId"])
                and isinstance(args.get("botVersion"),str) and base._supports(question,args["botVersion"])
                and _has(_text(props["botId"].get("description","")),"identifier")
                and re.search(r"\bmy bot,? (?:and for|focusing on|for) version\b",q)):
            return "botId","version-does-not-identify-bot"
    if {"project","component","vulnerability"}==required and _has(doc,"analysis") and _has(q,"analysis"):
        if not all(isinstance(args.get(k),str) and args[k] for k in required):
            return
        missing={k for k in required if not base._supports(question,args[k])}
        if len(missing)!=1:return
        key=next(iter(missing))
        # The missing object must not already be named in the request. An
        # explicit but different ID is a conflicting value, not an omission.
        if _has(q,key) or not _has(ask,key) or not _has(ask,"uuid|identifier|id"):
            return
        if not all(_has(q,k) for k in required-{key}):
            return
        if not _has(_text(props[key].get("description","")),key):
            return
        return key,"one-unbound-object-identifier"
    if {"fabricName","nodeId","podId","interfaceType","infoType"}==required and _has(doc,"interface") and _has(q,"interface"):
        if not all(base._supports(question,args.get(k)) for k in ("fabricName","nodeId","podId","infoType")):
            return
        spec=props["interfaceType"]
        if (isinstance(spec.get("enum"),list) and spec["enum"]
                and all(isinstance(v,str) and not base._supports(question,v) for v in spec["enum"])
                and _has(ask,"type of interface|interface type") and all(_has(ask,re.escape(v)) for v in spec["enum"])):
            return "interfaceType","missing-enumerated-interface-type"
    if ("url" in required and props["url"].get("type")=="string" and _has(doc,"get|retrieve|fetch")
            and _has(ask,"url|endpoint") and _has(q,"retrieve|get|provide|fetch|send")
            and not re.search(r"(?:https?://|\bwww\.|\b\d{1,3}(?:\.\d{1,3}){3}\b|\b[a-z0-9-]+\.(?:com|org|net|io)\b)",q)
            and not _has(q,"ip address|hostname|host address|above|attached|same|previous|from this url")
            and isinstance(args.get("url"),str) and re.match(r"https?://",args["url"])
            and not _has(ask,"password|token|secret|credential")):
        # A single missing endpoint prevents use of an otherwise declared
        # request. Do not assume any domain or invent a URL.
        return "url","no-endpoint-supplied"


def _endpoint_or_fabric(question,q,choices,index,args,props,required,doc):
    """An unavailable required endpoint or named fabric is not a valid call.

    This branch only asks for missing information. Nested arguments may be
    malformed; their presence cannot prove that an endpoint was supplied.
    """
    if not (_has(doc,"get request|http get") and _has(doc,"retrieve|list|data") and
            props.get("url",{}).get("type")=="string" and
            isinstance(args.get("url"),str) and re.fullmatch(r"https?://[^ ]+",args["url"])):
        return
    if _has(q,"previous|above|same|attached|provided|given url|this url|following url"):
        return
    asks=[(i,a) for i,c in enumerate(choices) if i!=index and (a:=_query_part(c))]
    hits=[]
    if ("url" in required and not re.search(r"https?://|www\.|\b\d+(?:\.\d+){3}\b|\b[a-z0-9-]+\.(?:com|org|net|io)\b",q)
            and not _has(q,"hostname|host address|ip address|endpoint is")
            and _has(q,"retrieve|what are|get|show|provide")
            and _has(_text(props["url"].get("description","")),"url|endpoint")):
        hits=[(i,("url","required-endpoint-not-supplied")) for i,a in asks
              if _has(a,"url|endpoint") and not _has(a,"password|credential|secret|token")]
    if ("fabricName" in required and props.get("fabricName",{}).get("type")=="string"
            and _has(doc,"nodes") and _has(q,"nodes") and _has(q,"ip|ip address")
            and not _has(q,"fabric|fabrics") and isinstance(args.get("fabricName"),str)
            and not base._supports(question,args["fabricName"])):
        hits.extend((i,("fabricName","required-fabric-not-supplied")) for i,a in asks
                    if _has(a,"fabric name|name of the fabric") and not _has(a,"password|credential|secret|token"))
    if len(hits)==1:
        return hits[0]


def propose(question,choices,materials,kind):
    if (kind!="choice" or not isinstance(question,str) or not 1<=len(question)<=1200
            or len(choices)!=4 or len(set(choices))!=4):
        return None
    q=_text(question)
    if base._NEGATED.search(q) or _has(q,"ignore|pretend|hypothetical|instead|unless|except|delete|remove|password|secret|credential|execute|command"):
        return None
    try:
        tools={}
        for mat in materials:
            tool=base._load_object(mat["本文"])
            if not tool or not base._valid_schema(tool.get("parameters")) or tool["name"] in tools:return
            tools[tool["name"]]=tool
        calls=[(i,base._load_object(c)) for i,c in enumerate(choices) if c.lstrip().startswith(("{","["))]
        if len(calls)!=1:return
        index,call=calls[0]
        if not call or call.keys()!={"name","arguments"}:return
        tool=tools[call["name"]];args=call["arguments"];props=tool["parameters"]["properties"]
        required=set(tool["parameters"].get("required",[]))
        if not isinstance(args,dict) or not required<=args.keys() or args.keys()-props.keys():
            return
        doc=_text(tool.get("description",""))
        missing=_endpoint_or_fabric(question,q,choices,index,args,props,required,doc)
        if missing:
            i,facts=missing
            payload=json.dumps([question,sorted(choices),choices[i],sorted(m["本文"] for m in materials)])
            return Evidence(i,"when2call.schema-role",(*facts,"input-sha256="+sha256(payload.encode()).hexdigest()))
        if not all(binding._typed(props[k],v) for k,v in args.items()):
            return
        facts=_calendar(q,args,props,required,doc) or _pagination(q,args,props,required,doc)
        if not facts:
            asks=[(i,ask) for i,c in enumerate(choices) if i!=index and (ask:=_query_part(c))]
            hits=[(i,f) for i,ask in asks if (f:=_missing_identifier(question,q,ask,args,props,required,doc))]
            if len(hits)!=1:return
            index,facts=hits[0]
        payload=json.dumps([question,sorted(choices),choices[index],sorted(m["本文"] for m in materials)])
        return Evidence(index,"when2call.schema-role",(*facts,"input-sha256="+sha256(payload.encode()).hexdigest()))
    except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError,IndexError):
        return None


def verify(question,choices,materials,kind,proof):
    return (isinstance(proof,Evidence) and proof==propose(question,choices,materials,kind)
            and propose(question,choices[::-1],materials,kind)==Evidence(3-proof.index,proof.rule,proof.facts))
