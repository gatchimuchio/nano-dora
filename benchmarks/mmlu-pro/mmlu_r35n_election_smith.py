# SPDX-License-Identifier: Apache-2.0
"""Exact Smith set for finite strict-ranking elections."""
import itertools,re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_election_support import read
from mmlu_r35n_logic_support import bind_text
from mmlu_model_support import result,clean
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,ps,t=r
    if t not in ("what is the smith set","how many candidates are in the smith set"):return None
    tr="smallest nonempty set whose members strictly defeat every outside candidate"
    for k in range(1,len(ns)+1):
        sets=[s for s in itertools.combinations(ns,k) if all(ps[a,b]>ps[b,a] for a in s for b in ns if b not in s)]
        if sets:
            if len(sets)!=1:return None
            s=sets[0]
            if t.startswith("how"):return result("r35_election_smith_size",tr,k,choices)
            hits=[]
            for i,c in enumerate(choices):
                m=re.fullmatch(r"\{([^{}]+)\}",clean(c))
                if m:
                    got=tuple(v.strip() for v in m[1].split(","))
                    if len(got)==len(s) and set(got)==set(s):hits.append(i)
            if len(hits)==1:return hits[0],"r35_election_smith_set",tr,repr(s)
            return None
