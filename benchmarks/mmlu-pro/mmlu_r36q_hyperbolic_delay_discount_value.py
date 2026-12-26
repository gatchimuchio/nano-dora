# SPDX-License-Identifier: Apache-2.0
"""Evaluate present subjective value and half value horizon under supplied hyperbolic discount coefficient."""
from mmlu_r36q_support import *
def calc(v,k,t):
    nonnegative(v,t);positive(k);d=1/(1+k*t)
    return d,v*d,1/k,-v*k/(1+k*t)**2
MODELS=(model('hypothetical deterministic reward subject to simple hyperbolic delay discounting',{'v':scalar('undiscounted reward value'),'k':scalar('positive hyperbolic discount coefficient per time'),'t':scalar('reward delay')},'hyperbolic_delay_discount_value','Evaluate present subjective value and half value horizon under supplied hyperbolic discount coefficient.',calc,
(('hyperbolic discount factor', 'rate', False), ('discounted subjective value', 'number', False), ('delay to half undiscounted value', 'number', False), ('derivative of discounted value by delay', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
