# SPDX-License-Identifier: Apache-2.0
"""Evaluate piecewise power gain/loss utility and supplied decision weights without assuming an unstated weighting rule."""
from mmlu_r34q_support import *
def calc(x,p,r,a,k):
    matching(x,p);total_prob(p);positive(k)
    if not 0<a<=4:raise ValueError("bounded power")
    v=tuple(float(z-r)**float(a) if z>=r else -float(k)*float(r-z)**float(a) for z in x)
    pos=sum(float(w)*u for w,u in zip(p,v) if u>=0);neg=sum(float(w)*u for w,u in zip(p,v) if u<0)
    return pos+neg,pos,neg,dot(x,p),sum(w for w,z in zip(p,x) if z<r)
MODELS=(model('abstract prospect valuation with additive supplied decision weights and power gain loss utility around fixed reference',{'x':vec('possible final payoffs'),'p':vec('supplied decision weights'),'r':scalar('reference payoff'),'a':scalar('common positive utility power'),'k':scalar('positive loss aversion coefficient')},'prospect_weighted_reference','Evaluate piecewise power gain/loss utility and supplied decision weights without assuming an unstated weighting rule.',calc,
(('weighted prospect reference relative valuation', 'number', True), ('weighted gains contribution', 'number', True), ('signed weighted losses contribution', 'number', True), ('payoff average using supplied weights', 'number', False), ('total supplied weight of losses', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
