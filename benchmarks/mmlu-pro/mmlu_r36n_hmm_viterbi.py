# SPDX-License-Identifier: Apache-2.0
"""Unique optimal hidden-state path or its joint probability."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_hmm_support import read
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,sy,p,a,b,xs,t=r
    if t not in ("which is the unique most probable hidden state sequence","what is the maximum joint path and observation probability"):return None
    n=len(ns);vs=[p[i]*b[i][xs[0]] for i in range(n)];path=[(i,) for i in range(n)];counts=[1 if x>0 else 0 for x in vs]
    for x in xs[1:]:
        nxt=[];np=[];nc=[]
        for j in range(n):
            vals=[vs[i]*a[i][j]*b[j][x] for i in range(n)];hi=max(vals);inds=[i for i,v in enumerate(vals) if v==hi];nxt.append(hi)
            np.append(path[inds[0]]+(j,));nc.append(min(2,sum(counts[i] for i in inds)) if hi else 0)
        vs,path,counts=nxt,np,nc
    high=max(vs);inds=[i for i,v in enumerate(vs) if v==high];tr="max-product dynamic programming over complete hidden-state paths; preserve tie multiplicity"
    if t.startswith("what"):return result("r36_hmm_viterbi_probability",tr,high,choices,"rate")
    if not high or sum(counts[i] for i in inds)!=1:return None
    vals=tuple(ns[i] for i in path[inds[0]])
    hits=[i for i,c in enumerate(choices) if tuple(x.strip() for x in clean(c).strip("()").split(","))==vals]
    if len(hits)==1:return hits[0],"r36_hmm_viterbi_path",tr,repr(vals)
