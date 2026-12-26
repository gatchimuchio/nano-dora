# SPDX-License-Identifier: Apache-2.0
"""Sign propagation through an explicitly monotone acyclic causal system."""
import re
from mmlu_model_support import clean
from collections import defaultdict
N=r"[a-z][a-z0-9_-]{0,30}"
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:in a monotone acyclic causal model|assume only these monotone causal effects apply)[:.]\s*(.+)[.;]\s*(?:if|when) (.+?) (increases|decreases),? what (?:happens to|is the effect on) (.+)",q)
    if not m:return None
    raw,src,delta,target=m.groups()
    if not re.fullmatch(N,src) or not re.fullmatch(N,target) or src==target:return None
    es=defaultdict(list);nodes=set()
    for s in re.split(r"\s*[.;]\s*",raw):
        a=re.fullmatch(rf"({N}) (increases|decreases|has a positive effect on|has a negative effect on) ({N})",s)
        if not a or a[1]==a[3]:return None
        x,op,y=a.groups();sign=1 if op in ("increases","has a positive effect on") else -1
        es[x].append((y,sign));nodes.update((x,y))
    if len(nodes)>32 or src not in nodes or target not in nodes:return None
    indeg={n:0 for n in nodes}
    for v in es.values():
        for y,_ in v:indeg[y]+=1
    todo=sorted(n for n,d in indeg.items() if not d)
    for n in todo:
        for y,_ in es[n]:
            indeg[y]-=1
            if indeg[y]==0:todo.append(y)
    if len(todo)!=len(nodes):return None
    effects=defaultdict(set);effects[src].add(1 if delta=="increases" else -1)
    for n in todo:
        for y,sign in es[n]:effects[y].update(p*sign for p in effects[n])
    signs=effects[target]
    words={1:{"increase","increases","rises","increases in "+target,target+" increases"},
           -1:{"decrease","decreases","falls","decreases in "+target,target+" decreases"}}
    if len(signs)==1:wanted=words[next(iter(signs))]
    elif len(signs)>1:wanted={"ambiguous","cannot be determined","indeterminate","depends on the magnitude of the effects"}
    else:wanted={"no effect","unchanged","does not change"}
    hits=[i for i,c in enumerate(choices) if clean(c) in wanted]
    if len(hits)==1:return hits[0],"r30_monotone_causal_sign",f"{src} {delta}; all signed paths to {target}: {sorted(signs)}",clean(choices[hits[0]])
    return None
