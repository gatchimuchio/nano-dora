# SPDX-License-Identifier: Apache-2.0
"""Execute complete typed natural-language projections on composed R36 knowledge."""
from mmlu_r34n_constraints import guarded
from mmlu_semantic_queries import project
from mmlu_r36n_kb import kb,term
from mmlu_r31n_vignette_frames import span
@guarded
def infer(q,choices):
    req=project(q)
    if not req or not req.polarity:return None
    g=kb();n=g.known(req.target)
    if req.mode in ("relation","characteristic") and n:
        r=req.relation if req.mode=="relation" else "characteristic"
        v=g.step(n,r);i=g.select_values(choices,v,r)
        if i is not None:return i,"r36_semantic_forward",f"typed subject {n}; explicit {r}: {v}",term(choices[i])
    if req.mode=="inverse":
        v=g.step(req.target,req.relation,True);i=g.select_values(choices,v)
        if i is not None:return i,"r36_semantic_inverse",f"explicit inverse {req.relation} edges to {req.target}: {v}",term(choices[i])
    if req.mode=="taxonomy":
        hits=[(i,g.path(c,req.target)) for i,c in enumerate(choices)]
        hits=[(i,p) for i,p in hits if p]
        if len(hits)==1:return hits[0][0],"r36_semantic_taxonomy",repr(hits[0][1]),term(choices[hits[0][0]])
    if req.mode=="describe" and n:
        hits=[(i,w) for i,c in enumerate(choices) if (w:=g.describe(c,n))]
        if len(hits)==1:return hits[0][0],"r36_semantic_definition",repr(hits[0][1]),n
    if req.mode=="diagnose":
        text=span(req.target)
        if text is None:return None
        rows=g.diagnostic(text,choices);ns={a for a,_,_ in rows}
        if len(ns)!=1:return None
        i=g.select(choices,ns)
        if i is not None:return i,"r36_semantic_diagnostic",repr(rows),term(choices[i])
