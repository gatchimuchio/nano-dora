# SPDX-License-Identifier: Apache-2.0
"""Check Pearl's sufficient back-door criterion for supplied DAG and observed sets."""
import re
from mmlu_r34n_dag import read,names,dsep,reach,N
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"which set satisfies the back-door criterion for the effect of ({N}) on ({N})",t)
    if not m or m[1]==m[2] or not set(m.groups())<=ns:return None
    x,y=m.groups();desc=reach(ns,es,{x});cut={(a,b) for a,b in es if a!=x};hits=[]
    for i,c in enumerate(choices):
        z=names(clean(c))
        if not z<=ns or y in z:return None
        if not z&desc and dsep(ns,cut,{x},{y},z):hits.append(i)
    if len(hits)==1:return hits[0],"r34_backdoor_criterion",f"remove outgoing edges of {x}; reject descendants; d-separate {x},{y}",clean(choices[hits[0]])
    return None
