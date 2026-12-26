# SPDX-License-Identifier: Apache-2.0
"""Schedule jobs in release order, account for idle intervals, and derive completion and wait vectors."""
from mmlu_r36q_support import *
def calc(a,b):
    matching(a,b);nonnegative(*a);positive(*b);n=len(a);c=[0]*n;w=[0]*n;t=idle=F(0)
    for i in sorted(range(n),key=lambda j:(a[j],j)):
        if a[i]>t:idle+=a[i]-t;t=a[i]
        w[i]=t-a[i];t+=b[i];c[i]=t
    return tuple(c),tuple(w),tuple(z-x for z,x in zip(c,a)),idle,mean(w)
MODELS=(model('nonpreemptive first come first served single processor scheduling with released jobs and lower index ties',{'a':vec('release time vector'),'b':vec('processing time vector')},'cpu_fcfs_arrival_times','Schedule jobs in release order, account for idle intervals, and derive completion and wait vectors.',calc,
(('completion time vector', 'vector', False), ('waiting time vector', 'vector', False), ('turnaround time vector', 'vector', False), ('processor idle time from zero', 'number', False), ('mean waiting time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
