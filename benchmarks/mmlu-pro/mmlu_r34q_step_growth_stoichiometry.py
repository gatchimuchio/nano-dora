# SPDX-License-Identifier: Apache-2.0
"""Carothers number-average degree for limiting-group conversion, plus inversion for target degree."""
from mmlu_r34q_support import *
def calc(r,p,d):
    probability(r,p);positive(r)
    if d<1:raise ValueError("target degree")
    f=1+r-2*r*p;positive(f)
    target=(1+r)*(1-1/d)/(2*r);probability(target)
    return (1+r)/f,f/(1+r),target,r*p,1-r*p
MODELS=(model('ideal bifunctional step growth polymerization with stoichiometric imbalance and equal functional group reactivity',{'r':rate('initial minor to major functional group ratio'),'p':rate('limiting group conversion'),'d':scalar('target number average degree of polymerization')},'step_growth_stoichiometry','Carothers number-average degree for limiting-group conversion, plus inversion for target degree.',calc,
(('number average degree of polymerization', 'number', False), ('remaining molecule count fraction relative to initial molecules', 'rate', False), ('required limiting group conversion at target degree', 'rate', False), ('majority functional group conversion fraction', 'rate', False), ('unreacted majority functional group fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
