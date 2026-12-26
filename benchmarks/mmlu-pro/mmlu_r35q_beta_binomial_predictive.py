# SPDX-License-Identifier: Apache-2.0
"""Exact beta-binomial predictive probability with positive integer shape and future sample size."""
from mmlu_r35q_support import *
def calc(a,b,n,k):
    a=integer(a,1,1000);b=integer(b,1,1000);n=integer(n,1,300);k=integer(k,0,n)
    def rise(x,m):return math.prod(range(x,x+m))
    w=F(math.comb(n,k)*rise(a,k)*rise(b,n-k),rise(a+b,n))
    m=F(n*a,a+b);v=F(n*a*b*(a+b+n),(a+b)**2*(a+b+1))
    return m,v,w,F(a*b,(a+b)**2*(a+b+1)),F(1,a+b+1)
MODELS=(model('beta distributed shared success probability with future exchangeable bernoulli count',{'a':scalar('beta alpha shape'),'b':scalar('beta beta shape'),'n':scalar('future trial count'),'k':scalar('target future success count')},'beta_binomial_predictive','Exact beta-binomial predictive probability with positive integer shape and future sample size.',calc,
(('future count expectation', 'number', False), ('future count variance', 'number', False), ('predictive probability of target count', 'rate', False), ('latent success probability variance', 'number', False), ('pairwise bernoulli count correlation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
