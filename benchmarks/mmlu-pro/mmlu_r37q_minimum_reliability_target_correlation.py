# SPDX-License-Identifier: Apache-2.0
"""Reverse attenuation constraint to derive minimum necessary unknown reliability of second measure."""
from mmlu_r37q_support import *
def calc(r0,a,t):
    if not -1<=r0<=1:raise ValueError("correlation")
    probability(a,t);positive(a,t);minimum=r0*r0/(a*t*t)
    if minimum>1:raise ValueError("impossible reliability requirement")
    return r0*r0,minimum,1-minimum,a*minimum
MODELS=(model('classical independent measurement error model with fixed observed correlation and desired bound on latent correlation magnitude',{'r0':scalar('observed correlation coefficient'),'a':scalar('known first measure reliability'),'t':scalar('maximum admissible latent correlation magnitude')},'minimum_reliability_target_correlation','Reverse attenuation constraint to derive minimum necessary unknown reliability of second measure.',calc,(('squared observed correlation', 'number', False), ('minimum second measure reliability', 'rate', False), ('maximum second measure error fraction', 'rate', False), ('minimum reliability product', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
