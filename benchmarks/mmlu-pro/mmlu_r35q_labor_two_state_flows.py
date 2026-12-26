# SPDX-License-Identifier: Apache-2.0
"""Two-state labor flow accounting computes next unemployment and flow-balanced equilibrium."""
from mmlu_r35q_support import *
def calc(u,s,f):
    probability(u,s,f);positive(s,f);a=(1-u)*s;b=u*f;z=u+a-b
    return a,b,z,s/(s+f),z-u
MODELS=(model('stationary sized abstract labor force with constant job finding and separation probabilities',{'u':rate('current unemployment fraction'),'s':rate('employed worker separation probability per period'),'f':rate('unemployed worker finding probability per period')},'labor_two_state_flows','Two-state labor flow accounting computes next unemployment and flow-balanced equilibrium.',calc,
(('new unemployment inflow fraction', 'rate', False), ('unemployment outflow fraction', 'rate', False), ('next period unemployment fraction', 'rate', False), ('stationary unemployment fraction', 'rate', False), ('net unemployment fraction change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
