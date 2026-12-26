# SPDX-License-Identifier: Apache-2.0
"""Compose conditional classification rules across independently sourced categories."""
from collections import defaultdict
from .conditional_classification import parse,request,truth
from .evidence_frames import Witness

def _closure(req,observations):
    rows=tuple(observations)
    if len(rows)>256:return None
    b=defaultdict(set);measures=defaultdict(set);edges=defaultdict(list)
    for fact in req.facts:
        if fact.relation=="value":measures[fact.operand].add(fact.value)
        else:b[fact.relation,fact.operand].add(fact.positive)
    if any(len(v)!=1 for v in b.values()) or any(len(v)!=1 for v in measures.values()):return None
    numeric={k:next(iter(v)) for k,v in measures.items()}
    boolean={k:next(iter(v)) for k,v in b.items()}
    scenario=Witness("question",req.span)
    trace={k:{scenario} for k in boolean}
    active={req.category:{scenario}}
    for r in rows:edges[r.category].append(r)
    for _ in range(64):
        changed=False
        for category in sorted(tuple(active)):
            for r in edges[category]:
                vals=[truth(c,boolean,numeric) for c in r.conditions]
                is_true=all(v is True for v in vals) if r.connective=="and" else any(v is True for v in vals)
                is_false=any(v is False for v in vals) if r.connective=="and" else all(v is False for v in vals)
                outcome=True if r.sufficient and is_true else False if r.necessary and is_false else None
                if outcome is None:continue
                key=("is",r.label)
                if key in boolean and boolean[key]!=outcome:return None
                if not outcome and r.label in active:return None
                evidence=set(active[category])|{r.witness}
                for c,v in zip(r.conditions,vals):
                    if v is outcome:evidence.update(trace.get((c.relation,c.operand),{scenario}))
                if key not in boolean:
                    boolean[key]=outcome;trace[key]=evidence;changed=True
                if outcome and r.label not in active:
                    active[r.label]=evidence;changed=True
        if len(active)>64 or len(boolean)>256:return None
        if not changed:return active,boolean,trace
    return None

def select(req,observations):
    if req is None:return None
    result=_closure(req,observations)
    if result is None:return None
    active,_,_=result
    hits=[i for i,v in enumerate(req.choices) if v in active and v!=req.category]
    if len(hits)!=1:return None
    proof=active[req.choices[hits[0]]]
    if len(proof-{Witness("question",req.span)})<2:return None
    return hits[0],tuple(sorted(proof))

def missing(req,observations):
    found=_closure(req,observations)
    if found is None:return ()
    return tuple((s,"classification",False) for s in sorted(found[0]) if s!=req.category)
