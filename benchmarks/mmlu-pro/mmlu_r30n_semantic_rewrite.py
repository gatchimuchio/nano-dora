# SPDX-License-Identifier: Apache-2.0
"""Bounded equivalent feature phrases; no similarity-based selection."""
from dataclasses import replace
from functools import lru_cache
import re
from mmlu_model_support import clean
from mmlu_semantic_features import witness,prepare
from mmlu_semantic_queries import project
from mmlu_r30n_kb import kb
_EQ=(
 ("opposes deviation","counteracts deviation","counteracts a deviation","opposes a deviation"),
 ("feedback signal","feedback information"),
 ("stabilizes system","stabilizes the system","makes the system stable"),
 ("by chance","at random"),
 ("participants assigned","participants allocated","subjects assigned","subjects allocated"),
 ("assign participants","allocate participants","assign subjects","allocate subjects"),
 ("absence of oxygen","in the absence of oxygen","without oxygen","no oxygen"),
 ("semipermeable membrane","semi-permeable membrane","partially permeable membrane","selectively permeable membrane"),
 ("water molecules","molecules of water"),
 ("solute concentration difference","difference in solute concentration","difference in solute concentrations"),
 ("heritable variation","inherited variation","inheritable variation"),
 ("differential reproduction","differences in reproductive success","unequal reproductive success"),
 ("one extreme trait value","one extreme value of a trait"),
 ("at the same time","simultaneously"),
 ("next best alternative","second-best alternative","best alternative forgone"),
 ("given up","foregone","forgone","sacrificed"),
 ("future frequency","subsequent frequency"),
 ("behavior","behaviour"),
 ("increases or decreases","rises or falls"),
 ("right to vote","voting rights"),
 ("spoken language","oral language"),
 ("mutual exchange","reciprocal exchange"),
 ("one after another","in succession","sequentially"),
 ("made up of","composed of","consists of"),
 ("at constant temperature","at fixed temperature"),
 ("at constant pressure","at fixed pressure"),
 ("smallest unit","minimal unit"),
 ("equal amounts","identical amounts"),
 ("the same individual","the same person"),
 ("two-way communication","bidirectional communication"),
 ("one-way communication","unidirectional communication"),
 ("buyer and seller","purchaser and seller"),
 ("physical goods","tangible goods"),
 ("without legal force","not legally binding"),
)
_sub={raw:group[0] for group in _EQ for raw in group}
_pat=re.compile(r"(?<![\w-])(?:"+"|".join(map(re.escape,sorted(_sub,key=len,reverse=True)))+r")(?![\w-])")
def rewrite(s):return _pat.sub(lambda m:_sub[m[0]],clean(s))
@lru_cache(maxsize=8192)
def converted(c):
    return replace(c,criteria=tuple(tuple(dict.fromkeys(rewrite(p) for p in group)) for group in c.criteria))
def infer(q,choices):
    query=project(q)
    if query is None or query.mode not in ("diagnose","describe"):return None
    g=kb();n=g.known(query.target)
    if n:
        rows=[]
        for i,c in enumerate(choices):
            matches=[]
            for d,record in g.concepts.get(n,()):
                old=witness(c,record)
                obs=witness(rewrite(c),converted(record))
                if old or obs:matches.append((d,old or obs,not bool(old)))
            if matches:rows.append((i,tuple(matches)))
        if len(rows)==1 and all(m[2] for m in rows[0][1]):
            i,w=rows[0];return i,"r30_semantic_definition",f"{n}: full normalized criteria {w}",n
        return None
    data=rewrite(query.target);prepared=prepare(data)
    if prepared is None:return None
    allowed={g.known(c) for c in choices}-{None}
    domains={d for a in allowed for d,_ in g.concepts.get(a,())}
    if not domains:return None
    rows=[]
    for a,recs in g.concepts.items():
        if a in g.ambiguous:continue
        for d,record in recs:
            if d in domains and (obs:=witness(data,converted(record),prepared=prepared)):
                rows.append((a,d,obs))
    names={a for a,_,_ in rows}
    if len(names)!=1:return None
    a=next(iter(names))
    if any(witness(query.target,c) for _,c in g.concepts[a]):return None
    i=g.select(choices,(a,))
    if i is not None:return i,"r30_semantic_diagnostic",repr(rows),a
    return None
