# SPDX-License-Identifier: Apache-2.0
"""Symmetric decomposition by average stratum rates and average composition shares."""
from mmlu_r34q_support import *
def calc(a,b,u,v):
    matching(a,b,u,v);total_prob(a);total_prob(b);probability(*u,*v)
    x=dot(a,u);y=dot(b,v);M=sum((p-q)*(r+s)/2 for p,q,r,s in zip(a,b,u,v));R=sum((p+q)*(r-s)/2 for p,q,r,s in zip(a,b,u,v))
    return x,y,x-y,M,R
MODELS=(model('two population aggregate event rate difference with matched strata and kitagawa symmetric decomposition',{'a':vec('first population stratum proportion vector'),'b':vec('second population stratum proportion vector'),'u':vec('first population stratum rates'),'v':vec('second population stratum rates')},'kitagawa_two_rate_decomposition','Symmetric decomposition by average stratum rates and average composition shares.',calc,
(('first aggregate event rate', 'rate', False), ('second aggregate event rate', 'rate', False), ('aggregate rate difference', 'number', False), ('composition difference component', 'number', False), ('stratum rate difference component', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
