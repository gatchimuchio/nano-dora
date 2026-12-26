# SPDX-License-Identifier: Apache-2.0
"""Aggregate numerator and denominator before rates, preserving exposure ordering."""
from mmlu_r37q_support import *
def calc(n0,c,v0,s0):
    matching(n0,c,v0,s0);n0=ints(n0,0,10**9);c=ints(c,0,10**9);v0=ints(v0,0,10**9);nonnegative(*s0)
    if any(not 0<=z<=y<=x for x,y,z in zip(n0,c,v0)):raise ValueError("funnel counts")
    N,C,V=sum(n0),sum(c),sum(v0);positive(N,C,V)
    return F(C,N),F(V,C),sum(s0)/C,sum(s0)/V
MODELS=(model('advertising campaign with disjoint channel counts for impressions clicks conversions and expenditure',{'n0':vec('channel impression count vector'),'c':vec('channel click count vector'),'v0':vec('channel conversion count vector'),'s0':vec('channel spend amount vector')},'campaign_weighted_funnel_metrics','Aggregate numerator and denominator before rates, preserving exposure ordering.',calc,(('aggregate click through fraction', 'rate', False), ('aggregate click to conversion fraction', 'rate', False), ('aggregate spend per click', 'number', False), ('aggregate spend per conversion', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
