# SPDX-License-Identifier: Apache-2.0
"""Expected number of a named state transition conditional on all evidence."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_hmm_support import read,forward,backward,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,sy,p,a,b,xs,t=r
    m=re.fullmatch(rf"what is the expected number of transitions from ({NAME}) to ({NAME})",t)
    if not m or not set(m.groups())<=set(ns):return None
    f=forward(p,a,b,xs);z=backward(a,b,xs);den=sum(f[-1])
    if not den:return None
    i,j=map(ns.index,m.groups());v=sum(f[k][i]*a[i][j]*b[j][x]*z[k+1][j] for k,x in enumerate(xs[1:]))/den
    return result("r36_hmm_expected_transitions","sum smoothed adjacent-state posterior masses over all adjacent observation times",v,choices)
