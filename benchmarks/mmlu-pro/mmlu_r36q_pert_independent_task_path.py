# SPDX-License-Identifier: Apache-2.0
"""Compute task estimates and variance, then sum independent estimates along fixed specified path."""
from mmlu_r36q_support import *
def calc(a,m,b):
    matching(a,m,b);nonnegative(*a)
    if any(x>y or y>z for x,y,z in zip(a,m,b)):raise ValueError("ordered duration estimates")
    u=tuple((x+4*y+z)/6 for x,y,z in zip(a,m,b));v=tuple(((z-x)/6)**2 for x,z in zip(a,b))
    return u,v,sum(u),sum(v),sqrt(sum(v))
MODELS=(model('fixed critical path with independent project task durations using classical pert three point approximation',{'a':vec('optimistic task duration vector'),'m':vec('most likely task duration vector'),'b':vec('pessimistic task duration vector')},'pert_independent_task_path','Compute task estimates and variance, then sum independent estimates along fixed specified path.',calc,
(('pert expected task duration vector', 'vector', False), ('pert approximate task variance vector', 'vector', False), ('expected path duration', 'number', False), ('approximate path variance', 'number', False), ('approximate path standard deviation', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
