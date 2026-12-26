# SPDX-License-Identifier: Apache-2.0
"""Constraint acceleration includes effective pulley inertia and unequal cord tensions."""
from mmlu_r35q_support import *
def calc(m,n,q,g):
    positive(m,n,q,g)
    if m<=n:raise ValueError("ordered distinct masses")
    a=(m-n)*g/(m+n+q);T=m*(g-a);U=n*(g+a)
    return a,T,U,T-U,q/(m+n+q)
MODELS=(model('ideal taut cord atwood system with specified pulley rotational inertia per radius squared',{'m':scalar('heavier hanging mass kilograms'),'n':scalar('lighter hanging mass kilograms'),'q':scalar('pulley inertia divided by radius squared kilograms'),'g':scalar('gravitational acceleration metres per second squared')},'massive_pulley_atwood','Constraint acceleration includes effective pulley inertia and unequal cord tensions.',calc,
(('heavy mass downward acceleration metres per second squared', 'number', False), ('heavy side cord tension newtons', 'number', False), ('light side cord tension newtons', 'number', False), ('cord tension difference newtons', 'number', False), ('pulley inertia fraction of total effective inertia', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
