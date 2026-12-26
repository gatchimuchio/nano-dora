# SPDX-License-Identifier: Apache-2.0
"""Evaluate ordered arrival times and packet sizes with finite token reservoir; no queueing or debt."""
from mmlu_r36q_support import *
def calc(a,s,b,r):
    matching(a,s);ordered(a);nonnegative(*a);positive(*s,b);nonnegative(r)
    q=b;t=F(0);out=[]
    for z,x in zip(a,s):
        q=min(b,q+r*(z-t));t=z
        hit=x<=q;out.append(int(hit))
        if hit:q-=x
    return tuple(out),sum(out),len(out)-sum(out),q
MODELS=(model('token bucket policer with full bucket initially continuous refill and drop of nonconforming packets',{'a':vec('nondecreasing arrival time vector'),'s':vec('packet size token vector'),'b':scalar('bucket token capacity'),'r':scalar('token refill rate per time')},'token_bucket_packet_admission','Evaluate ordered arrival times and packet sizes with finite token reservoir; no queueing or debt.',calc,
(('admission indicator vector', 'vector', False), ('admitted packet count', 'number', False), ('dropped packet count', 'number', False), ('remaining token quantity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
