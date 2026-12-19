# SPDX-License-Identifier: Apache-2.0
"""Bind an explicit ordinal measurement rubric to one recorded scalar.

The rating is the selected rubric's label, not a magnitude guessed from the
document or the position of the level. Every level has to parse into a range
on the same quantity, and the observed value must satisfy exactly one range.
"""
from decimal import Decimal
import re
from .records import _norm

_N=r"(?:-?\d{1,10}(?:\.\d{1,6})?)"
_UNITS={"percent":"%","percentage":"%","%":"%","hour":"h","hours":"h","h":"h","minute":"min","minutes":"min","min":"min","second":"s","seconds":"s","s":"s","kg":"kg","kilogram":"kg","kilograms":"kg","liter":"l","liters":"l","l":"l","millimeter":"mm","millimeters":"mm","mm":"mm","cm":"cm","m":"m","dollar":"usd","dollars":"usd","usd":"usd"}
_U="|".join(sorted(map(re.escape,_UNITS),key=len,reverse=True))
_SUB=r"[a-z][a-z -]{1,60}"
_BAD=re.compile(r"\b(?:corrected|revised|superseded|preliminary|estimated|hypothetical|pending|withdrawn|invalidated|void|disregard|retracted)\b")

def _bounds(text,subject):
    # A range without the requested subject cannot be bound to that field.
    s=_norm(text).rstrip(".")
    prefix=rf"(?:the )?{re.escape(subject)}(?: is| was| equals| falls| ranges)? "
    m=re.fullmatch(prefix+rf"(at least|at most|more than|less than|exactly) ({_N}) *({_U})",s)
    if m:
        op,n,unit=m.groups();n=Decimal(n)
        lower,upper,lc,uc={
            "at least":(n,None,True,False),"at most":(None,n,False,True),
            "more than":(n,None,False,False),"less than":(None,n,False,False),
            "exactly":(n,n,True,True)}[op]
        return lower,upper,lc,uc,_UNITS[unit]
    m=re.fullmatch(prefix+rf"(?:between|from) ({_N}) *({_U})? (?:and|to) ({_N}) *({_U}) (inclusive|exclusive)",s)
    if m:
        a,u,b,v,closed=m.groups()
        if u and _UNITS[u]!=_UNITS[v]:return None
        lo,hi=Decimal(a),Decimal(b)
        if lo>=hi:return None
        c=closed=="inclusive"
        return lo,hi,c,c,_UNITS[v]
    return None

def resolve(q,labels,descriptions,body,kind):
    if kind!="score" or len(q)>512 or len(body)>100000:return None
    q=_norm(q).rstrip("?.")
    m=re.fullmatch(rf"(?:rate|score|assess|evaluate) (?:the )?(?:recorded |reported |measured )?({_SUB})(?: according to (?:the )?(?:provided |given |following )?(?:rubric|scale|criteria))?",q)
    if not m:return None
    subject=m[1]
    subject=re.sub(r" according to (?:the )?(?:provided |given |following )?(?:rubric|scale|criteria)$","",subject)
    if re.search(r"\b(?:not|except|without|prior|previous|other|overall|combined|each|all|average|total)\b",subject):return None
    if _BAD.search(q) or _BAD.search(body.lower()):return None
    found=[]
    for n,line in enumerate(body.splitlines(),1):
        key,sep,value=_norm(line).partition(":")
        if sep and key==subject:
            value=value.strip()
            m=re.fullmatch(rf"({_N}) *({_U})",value)
            if not m:return None
            found.append((n,Decimal(m[1]),_UNITS[m[2]]))
    if len(found)!=1:return None
    line,value,unit=found[0]
    bounds=[_bounds(d,subject) for d in descriptions]
    if any(b is None or b[4]!=unit for b in bounds):return None
    def accepts(b):
        lo,hi,lc,uc,_=b
        return (lo is None or value>lo or (lc and value==lo)) and (hi is None or value<hi or (uc and value==hi))
    # Reject overlapping levels anywhere, including equality at a boundary.
    for i,a in enumerate(bounds):
        for b in bounds[i+1:]:
            disjoint=False
            for x,y in ((a,b),(b,a)):
                if x[1] is not None and y[0] is not None:
                    if x[1]<y[0] or (x[1]==y[0] and not (x[3] and y[2])):
                        disjoint=True
            if not disjoint:return None
    hits=[i for i,b in enumerate(bounds) if accepts(b)]
    if len(hits)==1:
        i=hits[0]
        return i,"ordinal.explicit_interval",(f"field={subject}",f"line={line}",f"value={value}",f"unit={unit}",f"range={bounds[i]}")
