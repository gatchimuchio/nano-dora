# SPDX-License-Identifier: Apache-2.0
"""Simulate shortest remaining processing time over bounded integer clock and measure completion and waiting."""
from mmlu_r36q_support import *
def calc(a,b):
    matching(a,b);a=ints(a,0,5000);b=ints(b,1,5000);r=list(b);n=len(a)
    if sum(b)+max(a)>20000:raise ValueError("clock budget")
    t=0;c=[0]*n;idle=0;cuts=0;last=None
    while any(r):
        k=[i for i in range(n) if a[i]<=t and r[i]]
        if not k:idle+=1;t+=1;last=None;continue
        i=min(k,key=lambda j:(r[j],j))
        if last is not None and last!=i and r[last]:cuts+=1
        r[i]-=1;t+=1;last=i
        if not r[i]:c[i]=t
    w=tuple(c[i]-a[i]-b[i] for i in range(n))
    return tuple(c),w,cuts,idle
MODELS=(model('shortest remaining processing time preemptive scheduling with integer unit ticks and lower index ties',{'a':vec('integer release time vector'),'b':vec('integer processing time vector')},'cpu_srtf_integer_release','Simulate shortest remaining processing time over bounded integer clock and measure completion and waiting.',calc,
(('completion time vector', 'vector', False), ('waiting time vector', 'vector', False), ('preemption count before job completion', 'number', False), ('idle tick count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
