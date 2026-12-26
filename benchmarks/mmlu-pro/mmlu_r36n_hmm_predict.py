# SPDX-License-Identifier: Apache-2.0
"""Next hidden-state or observation prediction after all current evidence."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_hmm_support import read,forward,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,sy,p,a,b,xs,t=r
    m=re.fullmatch(rf"what is the probability that the next (state|observation) is ({NAME})",t)
    if not m:return None
    f=forward(p,a,b,xs)[-1];den=sum(f)
    if not den:return None
    v=tuple(sum(f[i]*a[i][j] for i in range(len(ns)))/den for j in range(len(ns)))
    if m[1]=="state" and m[2] in ns:x=v[ns.index(m[2])]
    elif m[1]=="observation" and m[2] in sy:x=sum(v[i]*b[i][sy.index(m[2])] for i in range(len(ns)))
    else:return None
    return result("r36_hmm_predict","filter current distribution, advance transition, optionally marginalize emissions",x,choices,"rate")
