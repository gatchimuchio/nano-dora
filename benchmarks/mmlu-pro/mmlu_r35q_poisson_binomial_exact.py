# SPDX-License-Identifier: Apache-2.0
"""Use coefficient convolution for Poisson-binomial count probabilities and moments."""
from mmlu_r35q_support import *
def calc(p,k):
    probability(*p);k=integer(k,0,len(p));w=[F(1)]
    if not p or len(p)>100:raise ValueError("trial count")
    for x in p:
        w=[(w[i]*(1-x) if i<len(w) else 0)+(w[i-1]*x if i else 0) for i in range(len(w)+1)]
    return sum(p),sum(x*(1-x) for x in p),w[k],sum(w[k:]),w[0]
MODELS=(model('sum of independent nonidentical bernoulli indicators with explicit probability vector',{'p':vec('ordered trial success probabilities'),'k':scalar('specified success count')},'poisson_binomial_exact','Use coefficient convolution for Poisson-binomial count probabilities and moments.',calc,
(('count mean', 'number', False), ('count variance', 'number', False), ('probability of specified count', 'rate', False), ('probability of at least specified count', 'rate', False), ('probability of zero successes', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
