# SPDX-License-Identifier: Apache-2.0
"""Compose R38's knowledge with established typed relations, as a fallback only.

No unknown negative facts are inferred. Every returned value must be backed
by explicit subject/role edges or a complete classification/feature witness.
"""
from functools import lru_cache
import importlib
import re
from mmlu_model_support import clean
from mmlu_r37n_indexed_view import IndexedView
from mmlu_r32n_kb import term,R,ROLES,V,VERBS
from mmlu_semantic_queries import project
from mmlu_r31n_vignette_frames import span
from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS

@lru_cache(maxsize=1)
def kb():
    from mmlu_r38k_graphs import GRAPHS_R38K
    old=tuple(g for r in range(30,38) for g in getattr(importlib.import_module(f"mmlu_r{r}_graphs"),f"GRAPHS_R{r}"))
    return IndexedView((*GRAPHS,*NEW_GRAPHS,*old,*GRAPHS_R38K))

def pack(i,rule,proof,choices):
    return None if i is None else (i,"r38_"+rule,repr(proof),term(choices[i]))

def infer(q,choices,*,kb_get=kb,rule_prefix="r38_"):
    def pack(i,rule,proof,choices):
        return None if i is None else (i,rule_prefix+rule,repr(proof),term(choices[i]))
    t=clean(q)
    if len(t)>1800:return None
    if re.search(r"\b(?:except|incorrect|false|not true|least likely|not correct|not a)\b",t):return None
    # Subject/value interoperation across independently typed graph edges.
    m=re.fullmatch(rf"what (?:is|are) (?:a|the) ({R}) of (.+?) (?:that|which) (?:is|are) also (?:a |the )?({R}) of (.+)",t)
    if m:
        g=kb_get();a,b=g.known(m[2]),g.known(m[4]);r,s=ROLES[m[1]],ROLES[m[3]]
        if a is None or b is None or a==b:return None
        av,bv=g.step(a,r),g.step(b,s)
        if not av or not bv:return None
        common=tuple(x for x in av if any(g.equal(x,y) for y in bv))
        return pack(g.select_values(choices,common,r),"composed_shared_roles",(a,r,b,s,common),choices)
    m=re.fullmatch(rf"which(?: of the following)?(?: [a-z-]+){{0,3}} ({V}) (.+?) and also ({V}) (.+)",t)
    if m:
        g=kb_get();r,s=VERBS[m[1]],VERBS[m[3]]
        if r==s and g.equal(m[2],m[4]):return None
        a=set(g.step(m[2],r,True));b=set(g.step(m[4],s,True))
        if not a or not b:return None
        values=a&b
        return pack(g.select(choices,values),"composed_role_conjunction",(r,m[2],s,m[4],sorted(values)),choices)
    m=re.fullmatch(rf"what (?:is|are) (?:a|the) ({R}) of (?:a|the) ({R}) of (.+)",t)
    if m:
        g=kb_get();a=g.known(m[3]);r,s=ROLES[m[2]],ROLES[m[1]]
        if not a:return None
        paths=g.chain(a,((r,False),(s,False)))
        if not paths:return None
        return pack(g.select_values(choices,{p[-1] for p in paths},s),"composed_role_chain",paths,choices)
    req=project(q)
    if req is None or not req.polarity or req.mode=="statement":return None
    g=kb_get();n=g.known(req.target)
    if req.mode in ("relation","characteristic") and n:
        r=req.relation if req.mode=="relation" else "characteristic"
        v=g.step(n,r)
        return pack(g.select_values(choices,v,r),"composed_typed_relation",(n,r,v),choices)
    if req.mode=="inverse":
        v=g.step(req.target,req.relation,True)
        return pack(g.select_values(choices,v),"composed_typed_inverse",(req.target,req.relation,v),choices)
    if req.mode=="taxonomy":
        hits=[(i,p) for i,c in enumerate(choices) if (p:=g.path(c,req.target))]
        if len(hits)==1:return pack(hits[0][0],"composed_taxonomy",hits[0][1],choices)
    if req.mode=="describe" and n:
        hits=[(i,w) for i,c in enumerate(choices) if (w:=g.describe(c,n))]
        if len(hits)==1:return pack(hits[0][0],"composed_definition",hits[0][1],choices)
    if req.mode=="diagnose":
        text=span(req.target)
        if text is None:return None
        rows=g.diagnostic(text,choices);ns={a for a,_,_ in rows}
        if len(ns)==1:return pack(g.select(choices,ns),"composed_diagnostic",rows,choices)
    return None
