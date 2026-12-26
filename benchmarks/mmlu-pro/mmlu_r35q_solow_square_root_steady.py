# SPDX-License-Identifier: Apache-2.0
"""Savings equals effective-worker break-even capital requirement in positive steady state."""
from mmlu_r35q_support import *
def calc(s,d,n,k):
    probability(s,d,n);positive(s,k,d+n);K=(s/(d+n))**2;y=sqrt(K)
    return K,y,(1-s)*y,s*y,s*sqrt(k)-(d+n)*k
MODELS=(model('continuous solow growth model with square root output per worker and no technical progress',{'s':rate('constant savings fraction'),'d':rate('capital depreciation rate'),'n':rate('labor force growth rate'),'k':scalar('current capital per worker')},'solow_square_root_steady','Savings equals effective-worker break-even capital requirement in positive steady state.',calc,
(('steady capital per worker', 'number', False), ('steady output per worker', 'number', False), ('steady consumption per worker', 'number', False), ('steady investment per worker', 'number', False), ('current net change in capital per worker', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
