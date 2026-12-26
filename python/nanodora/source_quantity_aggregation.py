# SPDX-License-Identifier: Apache-2.0
"""Exact arithmetic over independently observed typed source quantities."""
from dataclasses import dataclass
from fractions import Fraction
import re
from .evidence_frames import entity, norm
from .quantity_comparison_memory import attribute, scalar, parse as _parse, Scalar

@dataclass(frozen=True)
class Request:
    mode:str
    slots:tuple[tuple[str,str],...]
    choices:tuple[Scalar,...]
    query:str

_DIMLESS=(0,0,0,0,0,0)
_TEMP=(0,0,0,1,0,0)
def _candidate(c,ratio=False):
    v=scalar(c)
    if ratio:
        if v and v.dimension in ("scalar:count",_DIMLESS):
            return Scalar(v.value,_DIMLESS)
        m=re.fullmatch(r"([+-]?\d+)\s*[:/]\s*(\d+)",c.strip())
        if m and int(m[2]):return Scalar(Fraction(int(m[1]),int(m[2])),_DIMLESS)
        return None
    return v

def _subjects(raw):
    es=tuple(entity(x) for x in re.split(r",\s*(?:and\s+)?|\s+and\s+",raw))
    return es if 2<=len(es)<=8 and all(es) and len(set(es))==len(es) else ()

def _slot(a,s):
    a,s=attribute(a),entity(s)
    return (s,a) if a and s else None

def request(question,choices):
    q=norm(question).strip(" ?")
    if not q.startswith(("what is ","which of the following is ")) or len(q)>450:return None
    q=re.sub(r"^(?:what is|which of the following is) (?:the )?","",q)
    slots=();mode=None
    if m:=re.fullmatch(r"(total|sum|mean|average|range) (?:of |in )?(.+?) of (.+)",q):
        mode={"average":"mean","sum":"total"}.get(m[1],m[1])
        a=attribute(m[2]);subs=_subjects(m[3])
        if a and subs:slots=tuple((s,a) for s in subs)
    elif m:=re.fullmatch(r"(ratio|quotient|product) of (.+?) of (.+?) (?:to|divided by|and|times) (.+?) of (.+)",q):
        mode="ratio" if m[1]=="quotient" else m[1]
        slots=(_slot(m[2],m[3]),_slot(m[4],m[5]))
    elif m:=re.fullmatch(r"(ratio of|percentage change in|percent change in|relative change in) (.+?) (?:of|from) (.+?) to (.+)",q):
        mode="ratio" if m[1]=="ratio of" else "relative"
        slots=(_slot(m[2],m[3]),_slot(m[2],m[4]))
    elif m:=re.fullmatch(r"(?:fraction|proportion|percentage) of the combined (.+?) of (.+?) attributable to (.+)",q):
        mode="share";a=attribute(m[1]);subs=_subjects(m[2]);s=entity(m[3])
        if a and s in subs:slots=((s,a),*((x,a) for x in subs if x!=s))
    elif m:=re.fullmatch(r"(.+?) of (.+?) per (.+?) of (.+)",q):
        mode="ratio";slots=(_slot(m[1],m[2]),_slot(m[3],m[4]))
    if not slots or not all(slots) or len(set(slots))!=len(slots):return None
    ratio=mode in {"relative","share"} or mode=="ratio" and all(_candidate(c,True) is not None for c in choices)
    values=tuple(_candidate(c,ratio) for c in choices)
    if len(values)<2 or not all(values) or len(set(values))!=len(values):return None
    return Request(mode,tuple(slots),values," ".join(slots[0]))

def _physical(d):
    return isinstance(d,tuple) and len(d)==6

def parse(source,text):
    for r in _parse(source,text):
        if not re.search(r"\b(?:was|had)\b",r.witness.span,re.I):
            yield r

def select(req,observations):
    all_rows=tuple(o for o in observations if (o.subject,o.attribute) in req.slots)
    data={};witnesses=set()
    for s,a in req.slots:
        rows=[o for o in all_rows if (o.subject,o.attribute)==(s,a)]
        pos={o.quantity for o in rows if o.positive};neg={o.quantity for o in rows if not o.positive}
        if len(pos)!=1 or pos&neg:return None
        data[s,a]=next(iter(pos));witnesses.update(o.witness for o in rows if o.positive)
    vals=tuple(data[k] for k in req.slots);dims={v.dimension for v in vals}
    xs=[v.value for v in vals];d=vals[0].dimension
    if _TEMP in dims and req.mode!="mean":return None
    try:
        if req.mode in {"total","mean","range","relative","share"}:
            if len(dims)!=1:return None
            if req.mode=="total":y=sum(xs)
            elif req.mode=="mean":y=sum(xs)/len(xs)
            elif req.mode=="range":y=max(xs)-min(xs)
            elif req.mode=="relative":y=(xs[1]-xs[0])/xs[0];d=_DIMLESS
            else:
                if any(x<0 for x in xs):return None
                y=xs[0]/sum(xs);d=_DIMLESS
        else:
            a,b=vals
            if req.mode=="ratio" and a.dimension==b.dimension:
                y=a.value/b.value;d=_DIMLESS
            elif _physical(a.dimension) and _physical(b.dimension):
                if req.mode=="ratio":y=a.value/b.value;d=tuple(x-z for x,z in zip(a.dimension,b.dimension))
                else:y=a.value*b.value;d=tuple(x+z for x,z in zip(a.dimension,b.dimension))
            else:return None
    except ZeroDivisionError:return None
    target=Scalar(y,d)
    hits=[i for i,v in enumerate(req.choices) if v==target]
    return (hits[0],tuple(sorted(witnesses))) if len(hits)==1 else None
