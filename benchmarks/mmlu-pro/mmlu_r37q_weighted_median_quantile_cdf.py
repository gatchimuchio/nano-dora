# SPDX-License-Identifier: Apache-2.0
"""Sort and aggregate mass, then use lower inverse cumulative quantile."""
from mmlu_r37q_support import *
def calc(x,w,p):
    matching(x,w);total_prob(w);probability(p);positive(p)
    hist={}
    for u,v in zip(x,w):hist[u]=hist.get(u,F(0))+v
    cum=F(0);q=None
    for u,v in sorted(hist.items()):
        cum+=v
        if q is None and cum>=p:q=u
    mu=dot(x,w)
    return q,mu,dot(tuple((u-mu)**2 for u in x),w),sum(v for u,v in hist.items() if u<q)
MODELS=(model('weighted empirical distribution with finite nonnegative normalized masses',{'x':vec('support coordinate vector'),'w':vec('probability weight vector'),'p':scalar('target probability')},'weighted_median_quantile_cdf','Sort and aggregate mass, then use lower inverse cumulative quantile.',calc,(('lower inverse cdf quantile', 'number', False), ('weighted population mean', 'number', False), ('weighted population variance', 'number', False), ('strictly lower quantile mass', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
