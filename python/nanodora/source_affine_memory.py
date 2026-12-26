# SPDX-License-Identifier: Apache-2.0
"""Exact source-bound affine relationships between like-dimensional attributes."""
from collections import defaultdict,deque
from dataclasses import dataclass
from fractions import Fraction
import re
from .evidence_frames import entity,sentences,Witness
from . import quantity_comparison_memory as quantity

@dataclass(frozen=True)
class Relation:
    subject:str
    relation:str
    object:str
    factor:Fraction
    offset:quantity.Scalar|None
    witness:Witness

_TEMP=(0,0,0,1,0,0)
_NUM=r"[+]?(?:\d+(?:\.\d+)?|\d+/\d+)"
_MULT={"twice":Fraction(2),"double":Fraction(2),"half":Fraction(1,2),"triple":Fraction(3),"three times":Fraction(3)}

def parse(source,text):
    # Do not combine a current equation with a historical measurement.
    yield from (o for o in quantity.parse(source,text) if not re.search(r"\b(?:was|had)\b",o.witness.span,re.I))
    for line,span in sentences(text):
        m=re.fullmatch(r"(?:the )?(.+?) of (.+?) (?:is|equals) (.+?) that of (.+)",line,re.I)
        if m:
            ar,su,raw,ob=m.groups()
        elif m:=re.fullmatch(r"(?:the )?(?P<ar>.+?) of (.+?) (?:is|equals) (.+?) (?:the )?(?P=ar) of (.+)",line,re.I):
            ar,su,raw,ob=m.groups()
        elif m:=re.fullmatch(r"(.+?) (?:has|have) (.+?) (?:the )?(.+?) of (.+)",line,re.I):
            su,raw,ar,ob=m.groups()
        elif m:=re.fullmatch(r"(.+?)[’']s (.+?) (?:is|equals) (.+?) (.+?)[’']s",line,re.I):
            su,ar,raw,ob=m.groups()
        elif m:=re.fullmatch(r"(?:the )?(.+?) of (.+?) (exceeds|falls short of) that of (.+?) by (.+)",line,re.I):
            ar,su,op,ob,amount=m.groups()
            raw=amount+(" greater than" if op.lower()=="exceeds" else " less than")
        else:continue
        # Some ratios require an explicit 'of', even before a repeating noun.
        attr,a,b=quantity.attribute(ar),entity(su),entity(ob)
        if not attr or not a or not b or a==b:continue
        raw=raw.strip()
        factor=None;offset=None
        try:
            if raw.lower().removesuffix(" of") in _MULT:factor=_MULT[raw.lower().removesuffix(" of")]
            elif n:=re.fullmatch(rf"({_NUM})\s+times",raw,re.I):factor=Fraction(n[1])
            elif n:=re.fullmatch(rf"({_NUM})\s*%(?:\s+of)?",raw,re.I):factor=Fraction(n[1])/100
            elif n:=re.fullmatch(r"(.+?)\s+(greater|less|higher|lower|more) than",raw,re.I):
                s=quantity.scalar(n[1])
                if s and s.value>=0 and s.dimension!=_TEMP:
                    factor=Fraction(1);offset=quantity.Scalar(s.value*(-1 if n[2].lower() in {"less","lower"} else 1),s.dimension)
            elif raw.lower() in {"equal to","the same as"}:factor=Fraction(1)
        except (ValueError,ZeroDivisionError):continue
        if factor is not None and 0<factor<=10**9:
            yield Relation(a,attr,b,factor,offset,Witness(source,span))

def request(question,choices):return quantity.request(question,choices)

def _collect(req,observations):
    obs=tuple(observations)
    if len(obs)>512:return None
    rel=[r for r in obs if isinstance(r,Relation) and r.relation==req.attribute]
    facts=[r for r in obs if isinstance(r,quantity.Observation) and r.attribute==req.attribute]
    adj=defaultdict(list)
    for e in rel:
        adj[e.object].append((e.subject,e.factor,e.offset,e.witness))
        off=None if e.offset is None else quantity.Scalar(-e.offset.value/e.factor,e.offset.dimension)
        adj[e.subject].append((e.object,1/e.factor,off,e.witness))
    return adj,facts

def select(req,observations):
    if req is None:return None
    collected=_collect(req,observations)
    if collected is None:return None
    adj,facts=collected
    if not adj:return None
    bysubject=defaultdict(list)
    for f in facts:bysubject[f.subject].append(f)
    solved={};proof=set();used_relation=False
    for root in req.subjects:
        if root in solved:continue
        nodes={root};todo=deque([root])
        while todo:
            u=todo.popleft()
            for v,_,_,_ in adj[u]:
                if v not in nodes:
                    nodes.add(v);todo.append(v)
        seeds=[f for s in sorted(nodes) for f in bysubject[s] if f.positive]
        if not seeds:return None
        dimensions={f.quantity.dimension for f in seeds}
        dimensions.update(off.dimension for s in nodes for _,_,off,_ in adj[s] if off is not None)
        if len(dimensions)!=1:return None
        dim=next(iter(dimensions))
        if dim==_TEMP and any(adj[s] for s in nodes):return None
        values={seeds[0].subject:seeds[0].quantity.value}
        todo=deque(values)
        proof.update(f.witness for f in seeds)
        while todo:
            u=todo.popleft()
            for v,k,offset,w in adj[u]:
                value=k*values[u]+(offset.value if offset else 0)
                if value.numerator.bit_length()>512 or value.denominator.bit_length()>512:return None
                if v in values:
                    if values[v]!=value:return None
                else:
                    values[v]=value;todo.append(v)
                proof.add(w);used_relation=True
        for s in nodes:
            v=quantity.Scalar(values[s],dim)
            if any((v==f.quantity)!=f.positive for f in bysubject[s]):return None
            solved[s]=v
    if not used_relation:return None
    observations=[quantity.Observation(s,req.attribute,solved[s],next(iter(sorted(proof)))) for s in req.subjects]
    result=quantity.select(req,observations)
    return (result[0],tuple(sorted(proof))) if result is not None else None

def missing(req,observations):
    collected=_collect(req,observations)
    if collected is None:return ()
    adj,_=collected
    nodes=set(req.subjects);todo=deque((s,0) for s in sorted(nodes))
    while todo:
        s,depth=todo.popleft()
        if depth>=5:continue
        for v,_,_,_ in adj[s]:
            if v not in nodes:nodes.add(v);todo.append((v,depth+1))
    return tuple((s,req.attribute,inv) for s in sorted(nodes) for inv in (False,True))
