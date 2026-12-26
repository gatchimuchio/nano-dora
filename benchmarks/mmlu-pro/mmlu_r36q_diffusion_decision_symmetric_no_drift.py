# SPDX-License-Identifier: Apache-2.0
"""Compute upper absorption probability and expected decision duration for zero drift with specified variance rate."""
from mmlu_r36q_support import *
def calc(a,b,x,s):
    positive(a,b,s)
    if not -b<x<a:raise ValueError("interior start")
    p=(x+b)/(a+b);E=(x+b)*(a-x)/s
    return p,1-p,E
MODELS=(model('unbiased one dimensional brownian decision process from interior starting position with two absorbing boundaries',{'a':scalar('positive upper boundary coordinate'),'b':scalar('positive magnitude of lower boundary coordinate'),'x':scalar('initial interior coordinate'),'s':scalar('brownian increment variance per time')},'diffusion_decision_symmetric_no_drift','Compute upper absorption probability and expected decision duration for zero drift with specified variance rate.',calc,
(('probability of upper boundary absorption', 'rate', False), ('probability of lower boundary absorption', 'rate', False), ('expected boundary hitting decision time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
