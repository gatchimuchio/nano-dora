# SPDX-License-Identifier: Apache-2.0
"""Conditional independent Poisson counts given total form a binomial split."""
from mmlu_r34q_support import *
def calc(a,b,n,k):
    positive(a,b);n=integer(n,1,500);k=integer(k,0,n);p=a/(a+b)
    return p,n*p,n*p*(1-p),choose_prob(n,k,p),choose_prob(n,0,p)
MODELS=(model('conditional splitting of independent poisson counts at a fixed observed total',{'a':scalar('first poisson mean'),'b':scalar('second poisson mean'),'n':scalar('observed combined count'),'k':scalar('specified first count')},'poisson_conditional_split','Conditional independent Poisson counts given total form a binomial split.',calc,
(('conditional first category probability', 'rate', False), ('conditional expected first count', 'number', False), ('conditional first count variance', 'number', False), ('conditional probability of specified first count', 'rate', False), ('conditional probability of zero first count', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
