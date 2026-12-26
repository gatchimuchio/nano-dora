# SPDX-License-Identifier: Apache-2.0
"""Typed queries over all prior and new independently declared graphs."""
from mmlu_semantic_queries import project
from mmlu_semantic_features import witness,prepare
from mmlu_r30n_semantic_rewrite import converted,rewrite
from mmlu_model_support import clean
from mmlu_r31n_kb import kb,term
from mmlu_r31n_role_queries import out
def infer(q,choices):
    query=project(q)
    if query is None or query.mode=="statement":return None
    g=kb();n=g.known(query.target)
    if query.mode=="relation" and n:
        r=query.relation
        if r=="source":
            s=clean(q)
            if "cause of " in s:r="cause"
            elif "origin of " in s:r="origin"
        vs=g.values(n,r)
        return out(g,choices,vs,r,"r31_composed_ontology_relation",f"{n} --{r}--> {vs}")
    if query.mode=="inverse":
        ns=g.role_subjects(query.relation,query.target);i=g.select(choices,ns)
        if i is not None:return i,"r31_composed_ontology_inverse",f"{query.relation}={query.target}; subjects={ns}",term(choices[i])
    if query.mode=="taxonomy":
        rs=[(i,p) for i,c in enumerate(choices) if (p:=g.path(c,query.target))]
        if len(rs)==1:
            i,p=rs[0];return i,"r31_composed_ontology_taxonomy"," -> ".join(p),p[0]
    if n and query.mode in ("describe","characteristic"):
        rows=[]
        for i,c in enumerate(choices):
            if query.mode=="describe":
                m=tuple((d,w) for d,record in g.concepts.get(n,()) if (w:=witness(rewrite(c),converted(record))))
            else:
                m=tuple(v for v in g.values(n,"characteristic") if g.role_equal("characteristic",c,v))
                if not m:
                    m=tuple(p for _,record in g.concepts.get(n,()) for group in record.criteria for p in group if g.role_equal("characteristic",c,p))
            if m:rows.append((i,m))
        if len(rows)==1:
            i,m=rows[0];return i,"r31_composed_ontology_"+query.mode,f"{n}: {m}",n
    if not n and query.mode in ("diagnose","describe"):
        return diagnostic(query.target,choices,g)
    return None
def diagnostic(description,choices,g=None):
    g=g or kb();data=rewrite(description);pre=prepare(data)
    if pre is None:return None
    nodes={g.known(c) for c in choices}-{None}
    domains={d for n in nodes for d,_ in g.concepts.get(n,())}
    if not domains:return None
    rows=[]
    for n,records in g.concepts.items():
        if n in g.ambiguous:continue
        for d,c in records:
            if d in domains and (w:=witness(data,converted(c),prepared=pre)):rows.append((n,d,w))
    ns={n for n,_,_ in rows}
    if len(ns)==1:
        n=next(iter(ns));i=g.select(choices,(n,))
        if i is not None:return i,"r31_composed_ontology_diagnostic",repr(rows),n
    return None
