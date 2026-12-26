# SPDX-License-Identifier: Apache-2.0
"""Natural-language concepts and typed relations on an independent ontology."""
from mmlu_ontology_registry import ontology,extended_ontology
from mmlu_semantic_queries import project

def _infer(question,choices,g):
    q=project(question)
    if q is None or q.mode=="statement":return None
    node=g.known(q.target)
    if q.mode=="relation" and node:
        vals=g.values(node,q.relation)
        hits=[i for i,c in enumerate(choices) if any(g.value_equal(c,v) for v in vals)]
        if len(hits)==1:return hits[0],"ontology_relation",f"{node} --{q.relation}--> "+", ".join(vals),", ".join(vals)
    elif q.mode=="inverse":
        target=g.resolve(q.target)
        if target is None:return None
        ns=g.inverse(q.relation,target)
        hits=[i for i,c in enumerate(choices) if g.known(c) in ns]
        if len(hits)==1:return hits[0],"ontology_inverse_relation",f"registered {q.relation} relation to {target}",g.known(choices[hits[0]])
    elif q.mode=="taxonomy":
        target=g.resolve(q.target)
        if target is None:return None
        rows=[(i,g.ancestor_path(g.known(c),target)) for i,c in enumerate(choices)]
        hits=[(i,p) for i,p in rows if p]
        if len(hits)==1:
            i,p=hits[0];return i,"ontology_subtype_path"," -> ".join(p),p[0]
    elif q.mode in ("describe","characteristic") and node:
        hits=[(i,g.describes(c,node,full=q.mode=="describe")) for i,c in enumerate(choices)]
        hits=[(i,w) for i,w in hits if w]
        if len(hits)==1:
            i,w=hits[0];return i,"ontology_"+q.mode,f"{node}: "+str(w),node
    elif q.mode in ("describe","diagnose") and not node:
        matches=g.diagnostic(q.target,choices)
        ns={n for n,_,_ in matches}
        if len(ns)!=1:return None
        n=next(iter(ns));hits=[i for i,c in enumerate(choices) if g.known(c)==n]
        if len(hits)==1:return hits[0],"ontology_diagnostic",str(matches),n
    return None

def infer(question,choices):
    p=_infer(question,choices,ontology())
    return p if p is not None else _infer(question,choices,extended_ontology())
