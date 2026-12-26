# SPDX-License-Identifier: Apache-2.0
"""Run available shortest job, tie by lower input index, advance idle clock as needed."""
from mmlu_r37q_support import *
def calc(a,b):
    matching(a,b);nonnegative(*a);positive(*b);pending=set(range(len(a)));t=F(0);wait=[F(0)]*len(a);done=wait.copy();order=[]
    while pending:
        eligible=[i for i in pending if a[i]<=t]
        if not eligible:t=min(a[i] for i in pending);eligible=[i for i in pending if a[i]<=t]
        j=min(eligible,key=lambda i:(b[i],i));pending.remove(j);order.append(j);wait[j]=t-a[j];t+=b[j];done[j]=t
    return tuple(order),tuple(wait),tuple(done),mean(wait)
MODELS=(model('nonpreemptive shortest job first scheduling with distinct tie rule and release times',{'a':vec('nonnegative release times vector'),'b':vec('positive job duration vector')},'shortest_job_nonpreemptive_release','Run available shortest job, tie by lower input index, advance idle clock as needed.',calc,(('zero based execution order', 'vector', False), ('waiting times vector', 'vector', False), ('completion times vector', 'vector', False), ('mean waiting time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
