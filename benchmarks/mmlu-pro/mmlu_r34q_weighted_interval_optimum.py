# SPDX-License-Identifier: Apache-2.0
"""Sort by finish, combine compatible predecessors, retain count and extremal sizes of all maximum-weight schedules."""
from mmlu_r34q_support import *
def calc(A):
    scalar_grid(A)
    if len(A[0])!=3 or any(r[0]>=r[1] for r in A):raise ValueError("invalid intervals")
    A=sorted(A,key=lambda r:r[1]);d=[(F(0),1,0,0)]
    for i,(s,e,w) in enumerate(A):
        j=max([k+1 for k in range(i) if A[k][1]<=s]+[0])
        v,n,lo,hi=d[j];yes=(v+w,n,lo+1,hi+1);no=d[-1]
        if yes[0]>no[0]:d.append(yes)
        elif yes[0]<no[0]:d.append(no)
        else:d.append((v+w,n+no[1],min(yes[2],no[2]),max(yes[3],no[3])))
    return d[-1]
MODELS=(model('weighted interval scheduling with half open intervals and optional acceptance',{'A':mat('job start finish weight matrix')},'weighted_interval_optimum','Sort by finish, combine compatible predecessors, retain count and extremal sizes of all maximum-weight schedules.',calc,
(('maximum accepted total weight', 'number', False), ('number of distinct maximum weight accepted job sets', 'number', False), ('minimum accepted job count among optimal sets', 'number', False), ('maximum accepted job count among optimal sets', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
