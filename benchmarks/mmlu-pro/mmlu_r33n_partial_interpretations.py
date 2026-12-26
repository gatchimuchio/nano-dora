# SPDX-License-Identifier: Apache-2.0
"""Enumerate complete extensions of explicitly partial finite predicate facts."""
from itertools import product
import re
from mmlu_model_support import clean
from mmlu_r32n_set_language import literal
from mmlu_r32n_finite_relation import relation
from mmlu_r32n_finite_quantifiers import evaluation
def read(q):
    m=re.fullmatch(r"(?:partial finite interpretation|partial interpretation)\s*:\s*(?:universe|u)\s*=\s*(\{[^{}]*\})[;,]\s*(.+)[.;]\s*(.+)",clean(q))
    if not m:return None
    u=literal(m[1])
    if not u or len(u)>8:return None
    data={};unknown=[]
    for row in re.split(r"\s*;\s*",m[2]):
        p=re.fullmatch(r"(predicate|relation) ([a-z][a-z0-9_]{0,15})\s*:\s*true\s*=\s*(\{.*?\})\s*,\s*false\s*=\s*(\{.*?\})",row)
        if not p or p[2] in data:return None
        arity=1 if p[1]=="predicate" else 2;fn=literal if arity==1 else relation
        pos,neg=fn(p[3]),fn(p[4]);domain=set(u) if arity==1 else set(product(u,repeat=2))
        if pos is None or neg is None or pos&neg or not (pos|neg)<=domain:return None
        data[p[2]]=(arity,pos)
        unknown.extend((p[2],v) for v in sorted(domain-pos-neg,key=repr))
    if not 1<=len(data)<=8 or len(unknown)>10:return None
    return tuple(sorted(u)),data,tuple(unknown),m[3]
def worlds(data,unknown):
    for bits in product((False,True),repeat=len(unknown)):
        w={n:(k,set(v)) for n,(k,v) in data.items()}
        for bit,(n,v) in zip(bits,unknown):
            if bit:w[n][1].add(v)
        yield w
def infer(q,choices):
    observed=read(q)
    if not observed:return None
    u,data,unknown,t=observed
    m=re.fullmatch(r"which(?: of the following)?(?: (?:formula|statement|proposition))? (must be true|could be true|cannot be true|must be false|is possible)",t)
    if not m:return None
    cases=[]
    for c in choices:
        qcount=len(re.findall(r"\b(?:forall|exists|for all|there exists)\b|[∀∃]",clean(c)))
        if len(c)>300 or len(choices)*2**len(unknown)*len(u)**qcount>600000:return None
        row=[]
        for w in worlds(data,unknown):
            v=evaluation(clean(c),u,w)
            if v is None:return None
            row.append(v)
        cases.append(row)
    hits=[]
    for i,vs in enumerate(cases):
        ok=all(vs) if m[1]=="must be true" else not any(vs) if m[1] in ("must be false","cannot be true") else any(vs)
        if ok:hits.append(i)
    if len(hits)==1:return hits[0],"r33_open_world_quantified_models",f"{2**len(unknown)} admissible interpretations; {m[1]}",clean(choices[hits[0]])
    return None
