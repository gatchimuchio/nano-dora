# SPDX-License-Identifier: Apache-2.0
"""Pooled standard deviation with small-sample Hedges correction J approximately one minus three over four degrees of freedom minus one."""
from mmlu_r34q_support import *
def calc(n,m,a,b,u,v):
    n=integer(n,2);m=integer(m,2);nonnegative(u,v);d=n+m-2;s=((n-1)*u+(m-1)*v)/d;positive(s)
    sd=sqrt(s);eff=(a-b)/sd;j=1-F(3,4*d-1)
    return s,sd,eff,j,eff*j
MODELS=(model('two independent group means with pooled unbiased within group variances for hedges approximate correction',{'n':scalar('first group size'),'m':scalar('second group size'),'a':scalar('first group mean'),'b':scalar('second group mean'),'u':scalar('first group unbiased variance'),'v':scalar('second group unbiased variance')},'hedges_small_sample','Pooled standard deviation with small-sample Hedges correction J approximately one minus three over four degrees of freedom minus one.',calc,
(('pooled within group variance', 'number', False), ('pooled standard deviation', 'number', True), ('unadjusted cohens d', 'number', True), ('approximate small sample correction factor', 'number', False), ('approximately corrected hedges g', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
