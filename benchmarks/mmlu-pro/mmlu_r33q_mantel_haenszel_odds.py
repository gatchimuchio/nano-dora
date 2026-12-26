# SPDX-License-Identifier: Apache-2.0
"""Academic stratified contingency tables and common Mantel-Haenszel odds ratio."""
from mmlu_r33q_support import *
def calc(a,b,c,d):
    matching(a,b,c,d);a,b,c,d=map(lambda x:ints(x,1,10**7),(a,b,c,d));n=tuple(sum(x) for x in zip(a,b,c,d))
    u=sum(F(x*y,z) for x,y,z in zip(a,d,n));v=sum(F(x*y,z) for x,y,z in zip(b,c,n))
    return u/v,F(sum(a)*sum(d),sum(b)*sum(c)),tuple(F(x*y,w*z) for x,y,w,z in zip(a,d,b,c)),u,v
MODELS=(model('stratified two by two contingency tables for mantel haenszel common odds ratio with positive cell counts',{"a":vec("stratum exposed event counts"),"b":vec("stratum exposed nonevent counts"),"c":vec("stratum unexposed event counts"),"d":vec("stratum unexposed nonevent counts")},'mantel_haenszel_odds','Academic stratified contingency tables and common Mantel-Haenszel odds ratio.',calc,
(('mantel haenszel common odds ratio', 'number', False), ('crude pooled odds ratio', 'number', False), ('stratum specific odds ratios', 'vector', False), ('mantel haenszel numerator sum', 'number', False), ('mantel haenszel denominator sum', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
