# SPDX-License-Identifier: Apache-2.0
"""Compute bound and total abstract gas concentration without physiological treatment advice."""
from mmlu_r37q_support import *
def calc(H,s0,k,d):
    nonnegative(H,k,d);probability(s0);b=H*k*s0;positive(b+d)
    return b,b+d,b/(b+d),H*k*(1-s0)
MODELS=(model('abstract gas carrier with stipulated binding capacity saturation and dissolved concentration in a consistent volume',{'H':scalar('carrier concentration'),'s0':scalar('bound saturation fraction'),'k':scalar('capacity per carrier concentration'),'d':scalar('dissolved gas concentration')},'oxygen_transport_abstract_binding_capacity','Compute bound and total abstract gas concentration without physiological treatment advice.',calc,(('bound gas concentration', 'number', False), ('total gas concentration', 'number', False), ('bound proportion of total gas concentration', 'rate', False), ('unused carrier capacity concentration', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
