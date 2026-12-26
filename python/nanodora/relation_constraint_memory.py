# SPDX-License-Identifier: Apache-2.0
"""Conjunction of independently witnessed, typed relation constraints."""
from dataclasses import dataclass
from collections import defaultdict
import re
from .relation_path_memory import ROLES, _R, _P, _PASSIVE, _ART, _GENERIC, _step, parse
from .evidence_frames import entities, entity, norm

@dataclass(frozen=True)
class Constraint:
    anchor:str
    step:object

@dataclass(frozen=True)
class Request:
    mode:str
    constraints:tuple[Constraint,...]
    choices:tuple[str,...]
    query:str
    category:str|None
    tense:str

def request(question,choices):
    q=norm(question).strip(" ?")
    es=entities(choices)
    if len(es)<2 or len(q)>500:
        return None
    m=re.fullmatch(r"which(?: of (?:the following|these))?(?: (.+?))? (is|was) (?:both )?(.+)",q)
    if not m:
        return None
    cat=entity(m[1]) if m[1] else None
    if m[1] and not cat:
        return None
    if cat in _GENERIC:
        cat=None
    t=m[2]
    parts=re.split(r"\s+and\s+",m[3])
    if not 2<=len(parts)<=4:
        return None
    constraints=[]
    for p in parts:
        if a:=re.fullmatch(rf"{_ART}({_R}) of (.+)",p):
            v=entity(a[2]); step=_step(ROLES[a[1]],False,t)
        elif a:=re.fullmatch(rf"({_P}) (.+)",p):
            v=entity(a[2]); step=_step(_PASSIVE[a[1]],True,t)
        else:
            return None
        if not v:
            return None
        # Step navigates from anchor to candidate.
        constraints.append(Constraint(v,step))
    # Nominal 'capital of X': anchor X -> capital. Passive 'owned by X':
    # anchor owner X -> owned entity (inverse).
    if len(set(constraints))!=len(constraints):
        return None
    first=constraints[0]
    return Request("relation-conjunction",tuple(constraints),es,
                   first.anchor+" "+first.step.relation.replace("-"," "),cat,
                   "past" if t=="was" else "present")

def _evaluate(req,observations,missing=False):
    rows=tuple(observations)
    groups=[]
    needed=set()
    for c in req.constraints:
        step=c.step
        signs=defaultdict(set); proof=defaultdict(set)
        for r in rows:
            if r.relation!=step.relation or r.tense!=step.tense:
                continue
            if step.inverse and r.object==c.anchor:
                candidate=r.subject
            elif not step.inverse and r.subject==c.anchor:
                candidate=r.object
            else:
                continue
            signs[candidate].add(r.positive)
            if r.positive: proof[candidate].add(r.witness)
        if any(len(v)>1 for v in signs.values()):
            return () if missing else None
        if not signs:
            needed.add((c.anchor,step.relation,step.inverse))
        groups.append({k:proof[k] for k,v in signs.items() if v=={True}})
    if needed:
        return tuple(sorted(needed)) if missing else None
    reachable=set(groups[0]).intersection(*(set(g) for g in groups[1:]))
    if req.category:
        plausible={}
        for candidate in reachable:
            witnesses=[r for r in rows if r.subject==candidate and r.relation=="class" and
                       r.object==req.category and r.tense==req.tense]
            signs={r.positive for r in witnesses}
            if len(signs)>1:
                return () if missing else None
            if not signs:
                needed.add((candidate,"class",False))
                continue
            if signs=={True}: plausible[candidate]={r.witness for r in witnesses}
        reachable=set(plausible)
    else:
        plausible={k:set() for k in reachable}
    if missing:
        return tuple(sorted(needed))
    if needed or len(reachable)!=1:
        return None
    candidate=next(iter(reachable))
    if candidate not in req.choices:
        return None
    return req.choices.index(candidate),tuple(sorted(plausible[candidate].union(*(g[candidate] for g in groups))))

def select(req,observations):
    return _evaluate(req,observations)


def missing(req,observations):
    return _evaluate(req,observations,missing=True)
