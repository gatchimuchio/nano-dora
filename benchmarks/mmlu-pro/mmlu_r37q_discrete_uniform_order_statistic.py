# SPDX-License-Identifier: Apache-2.0
"""Raise the cumulative distribution and sum survival probabilities exactly."""
from mmlu_r37q_support import *
def calc(n,m,k):
    n=integer(n,1,50);m=integer(m,1,200);k=integer(k,1,m)
    cdf=lambda x:F(x,m)**n
    pmf=[cdf(x)-cdf(x-1) for x in range(1,m+1)]
    mu=sum(x*p for x,p in enumerate(pmf,1));variance=sum(x*x*p for x,p in enumerate(pmf,1))-mu*mu
    return cdf(k),pmf[k-1],mu,variance
MODELS=(model('maximum of independent draws from a discrete uniform integer support starting at one',{'n':scalar('independent draw count'),'m':scalar('support maximum'),'k':scalar('requested integer maximum')},'discrete_uniform_order_statistic','Raise the cumulative distribution and sum survival probabilities exactly.',calc,(('maximum cumulative probability', 'rate', False), ('maximum exact probability', 'rate', False), ('maximum expectation', 'number', False), ('maximum variance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
