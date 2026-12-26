# SPDX-License-Identifier: Apache-2.0
"""Order jobs by priority and input index and compute waiting and completion times."""
from mmlu_r37q_support import *
def calc(b,p):
    matching(b,p);positive(*b);order=tuple(sorted(range(len(b)),key=lambda j:(p[j],j)));wait=[F(0)]*len(b);end=wait.copy();clock=F(0)
    for j in order:wait[j]=clock;clock+=b[j];end[j]=clock
    return order,tuple(wait),tuple(end),mean(wait)
MODELS=(model('nonpreemptive priority scheduling of simultaneous jobs with smaller priority first and ties input order',{'b':vec('positive job burst vector'),'p':vec('numeric priority vector')},'fixed_priority_nonpreemptive_scheduling','Order jobs by priority and input index and compute waiting and completion times.',calc,(('zero based dispatch order', 'vector', False), ('waiting time in input order', 'vector', False), ('completion time in input order', 'vector', False), ('mean waiting time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
