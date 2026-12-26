# SPDX-License-Identifier: Apache-2.0
"""Iterate exact recurrence with bounds and retain the prefix sum."""
from mmlu_r37q_support import *
def calc(a,b,x,y,k):
    k=integer(k,2,200);t=[x,y]
    for _ in range(2,k+1):t.append(bounded(a*t[-1]+b*t[-2]))
    return t[-1],t[-2],sum(t),t[-1]-t[-2]
MODELS=(model('second order linear recurrence with explicit initial conditions and finite index',{'a':scalar('previous term multiplier'),'b':scalar('second previous term multiplier'),'x':scalar('initial zeroth term'),'y':scalar('initial first term'),'k':scalar('requested index')},'linear_homogeneous_recurrence_trace','Iterate exact recurrence with bounds and retain the prefix sum.',calc,(('requested sequence term', 'number', False), ('preceding sequence term', 'number', False), ('prefix sum through requested term', 'number', False), ('last first difference', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
