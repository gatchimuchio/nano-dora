# SPDX-License-Identifier: Apache-2.0
"""Simulated round-robin bursts and completion, waiting and response metrics."""
from mmlu_r34q_support import *
def calc(v,q):
    v=ints(v,1,100000);q=integer(q,1,100000)
    if not v or sum((x+q-1)//q for x in v)>100000:raise ValueError("simulation budget")
    left=list(v);r=[None]*len(v);d=[None]*len(v);time=0
    while any(left):
        for i,x in enumerate(left):
            if not x:continue
            if r[i] is None:r[i]=time
            k=min(q,x);time+=k;left[i]-=k
            if not left[i]:d[i]=time
    w=tuple(a-b for a,b in zip(d,v))
    return tuple(d),w,tuple(r),F(sum(w),len(v)),F(sum(d),len(v))
MODELS=(model('round robin processor scheduling with all jobs arriving at time zero and no context overhead',{'v':vec('ordered positive job burst vector'),'q':scalar('positive time quantum')},'round_robin_zero_arrivals','Simulated round-robin bursts and completion, waiting and response metrics.',calc,
(('completion time vector', 'vector', False), ('waiting time vector', 'vector', False), ('first response time vector', 'vector', False), ('mean waiting time', 'number', False), ('mean turnaround time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
