# SPDX-License-Identifier: Apache-2.0
"""Peak simultaneous half-open intervals and total duration at the peak."""
from collections import defaultdict
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import read
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    d,t=r;events=defaultdict(int)
    for a,b in d.values():events[a]+=1;events[b]-=1
    xs=sorted(events);cur=0;peak=0;duration=0
    for a,b in zip(xs,xs[1:]):
        cur+=events[a]
        if cur>peak:peak=cur;duration=b-a
        elif cur==peak:duration+=b-a
    if t=="what is the maximum number of simultaneously active intervals":v=peak
    elif t=="what is the total duration at peak concurrency":v=duration
    else:return None
    return result("r36_interval_concurrency","sweep exact grouped start/end events over half-open spans",v,choices)
