# SPDX-License-Identifier: Apache-2.0
"""Compare sourced attributes with exact units, subjects and measurement scope."""
from dataclasses import dataclass
from fractions import Fraction
import re
from .evidence_frames import entity, entities, sentences, Witness, norm
from .quantity_laws import _QTY, _number
from .finite_science_units import unit as read_unit

# Unit syntax denotes dimensions, not domain knowledge. Currency conversion
# or economic index/time conversion is never inferred.
_NUM=re.compile(r"^([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?:\s+(thousand|million|billion))?(?:\s+(people|persons|items|units))?$",re.I)
_CURRENCY=re.compile(r"^(USD|EUR|JPY|GBP|CAD|AUD)\s+([+-]?[\d,]+(?:\.\d+)?)(?:\s+(thousand|million|billion))?$",re.I)
_REL=re.compile(r"^(?:the )?(.+?)\s+of\s+(.+?)\s+(?:is|was|equals|measures)\s+(.+)$",re.I)
_POSSESSION=re.compile(r"^(.+?)\s+(?:has|had)\s+(?:a|an|the)\s+(.+?)\s+of\s+(.+)$",re.I)
_INVERSE=re.compile(r"^(.+?)[’']s\s+(.+?)\s+(?:is|was|equals|measures)\s+(.+)$",re.I)
_SCALE={"thousand":1000,"million":10**6,"billion":10**9}
_ATTR_REJECT=re.compile(r"\b(?:change|increase|decrease|difference|ratio|range|rate of change|"
                        r"estimate|projection|target|average of|per|compared|relative|former|current|"
                        r"minimum|maximum)\b",re.I)


@dataclass(frozen=True)
class Scalar:
    value:Fraction
    dimension:tuple|str


@dataclass(frozen=True)
class Observation:
    subject:str
    attribute:str
    quantity:Scalar
    witness:Witness
    positive:bool=True


@dataclass(frozen=True)
class Query:
    mode:str
    attribute:str
    subjects:tuple[str,...]
    choices:tuple
    query:str


def scalar(raw):
    v=raw.strip()
    if len(v)>100:
        return None
    if m:=_CURRENCY.fullmatch(v):
        try:
            return Scalar(Fraction(m[2].replace(",",""))*_SCALE.get(norm(m[3] or ""),1), m[1].upper())
        except ValueError:
            return None
    if m:=_NUM.fullmatch(v):
        return Scalar(Fraction(m[1].replace(",",""))*_SCALE.get(norm(m[2] or ""),1),"scalar:"+(norm(m[3]) if m[3] else "count"))
    if m:=_QTY.fullmatch(v):
        try:
            u=read_unit(m["unit"]) if m["unit"] else None
            if u is not None:
                x,_=_number(m["number"])
                return Scalar(x*u.scale+u.offset,tuple(u.dimensions))
        except (ValueError,OverflowError,ZeroDivisionError):
            pass
    return None


def attribute(raw):
    a=entity(raw)
    if not a or len(a.split())>9 or _ATTR_REJECT.search(a) or re.search(r"\d",a):
        return None
    return a


def parse(source,text):
    for s,span in sentences(text):
        m=_REL.fullmatch(s)
        if m:
            ar,su,va=m.groups()
        else:
            m=_INVERSE.fullmatch(s) or _POSSESSION.fullmatch(s)
            if not m:
                continue
            su,ar,va=m.groups()
        neg=re.match(r"not\s+",va,re.I)
        if neg: va=va[neg.end():]
        a,b,n=attribute(ar),entity(su),scalar(va)
        if a and b and n:
            yield Observation(b,a,n,Witness(source,span),not bool(neg))


def request(question,choices):
    q=norm(question).rstrip("?").strip()
    ch=tuple(choices)
    m=re.fullmatch(r"which(?: of (?:the following|these))?(?: one)? (?:has|had) (?:the )?(highest|largest|greatest|lowest|smallest|least|longest|shortest) (.+)",q)
    if m:
        a=attribute(m[2]); es=entities(ch)
        if a and es:
            return Query("max" if m[1] in {"highest","largest","greatest","longest"} else "min",a,es,es,a+" comparison")
    if m:=re.fullmatch(r"(?:what|which(?: of the following)?) (?:is|was) (?:the )?(.+?) of (.+)",q):
        a,s=attribute(m[1]),entity(m[2])
        values=tuple(scalar(c) for c in ch)
        if a and s and all(values) and len(set(values))==len(values):
            return Query("value",a,(s,),values,s+" "+a)
    if m:=re.fullmatch(r"what (?:is|was) the (?:absolute )?difference in (.+?) between (.+?) and (.+)",q):
        a,s,t=attribute(m[1]),entity(m[2]),entity(m[3])
        values=tuple(scalar(c) for c in ch)
        if a and s and t and s!=t and all(values) and len(set(values))==len(values):
            return Query("difference",a,(s,t),values,s+" "+t+" "+a)
    return None


def select(req,observations):
    relevant=tuple(o for o in observations if o.attribute==req.attribute and o.subject in req.subjects)
    rows=tuple(o for o in relevant if o.positive)
    if {(p.subject,p.quantity) for p in rows}&{(p.subject,p.quantity) for p in relevant if not p.positive}:
        return None
    options={s:{o.quantity for o in rows if o.subject==s} for s in req.subjects}
    if not all(len(v)==1 for v in options.values()):
        return None
    values={s:next(iter(v)) for s,v in options.items()}
    if len({v.dimension for v in values.values()})!=1:
        return None
    if req.mode=="value":
        target=values[req.subjects[0]]
        hits=[i for i,c in enumerate(req.choices) if c==target]
    elif req.mode=="difference":
        x,y=(values[s] for s in req.subjects)
        # Differences of offset units must be explicitly represented as
        # intervals; no implicit interpretation of absolute temperature.
        if isinstance(x.dimension,tuple) and x.dimension==(0,0,0,1,0,0):
            return None
        target=Scalar(abs(x.value-y.value),x.dimension)
        hits=[i for i,c in enumerate(req.choices) if c==target]
    else:
        f=max if req.mode=="max" else min
        extreme=f(v.value for v in values.values())
        hits=[i for i,c in enumerate(req.choices) if values[c].value==extreme]
    if len(hits)!=1:
        return None
    return hits[0],tuple(sorted({o.witness for o in rows}))
