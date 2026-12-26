# SPDX-License-Identifier: Apache-2.0
"""Deflate nominal growth by price level growth and compare additive approximation."""
from mmlu_r36q_support import *
def calc(i,p):
    if i<=-1 or p<=-1:raise ValueError("positive growth factors")
    r=(1+i)/(1+p)-1
    return r,1+r,i-p,i-p-r
MODELS=(model('single period gross nominal return and gross inflation with exact fisher adjustment',{'i':rate('nominal interest rate'),'p':rate('inflation rate')},'exact_fisher_real_interest','Deflate nominal growth by price level growth and compare additive approximation.',calc,
(('exact real return rate', 'rate', False), ('gross real growth factor', 'number', False), ('additive real rate approximation', 'rate', False), ('additive approximation minus exact rate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
