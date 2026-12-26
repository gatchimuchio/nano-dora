# SPDX-License-Identifier: Apache-2.0
"""Apply the specified abstract mitigation, proportional exclusion and cap in stated order; no jurisdictional doctrine inferred."""
from mmlu_r34q_support import *
def calc(g,m,f,c):
    nonnegative(g,m,c);probability(f)
    if m>g:raise ValueError("exclusion exceeds gross amount")
    a=g-m;b=a*(1-f);p=min(b,c)
    return a,a*f,b,p,b-p
MODELS=(model('hypothetical damages arithmetic under expressly supplied rule mitigation then claimant fault reduction then final payment cap',{'g':scalar('hypothetical gross compensable harm amount'),'m':scalar('hypothetical avoidable excluded amount'),'f':rate('hypothetical claimant excluded fault fraction'),'c':scalar('hypothetical final payment cap')},'abstract_damage_allocation','Apply the specified abstract mitigation, proportional exclusion and cap in stated order; no jurisdictional doctrine inferred.',calc,
(('remaining harm after mitigation exclusion', 'number', False), ('amount excluded by fault fraction', 'number', False), ('amount after proportional reduction before cap', 'number', False), ('final payable amount under supplied hypothetical rule', 'number', False), ('further reduction attributable to cap', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
