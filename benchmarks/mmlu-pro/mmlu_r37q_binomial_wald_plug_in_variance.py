# SPDX-License-Identifier: Apache-2.0
"""Use binomial likelihood plug-in and null variance and squared standardized statistic."""
from mmlu_r37q_support import *
def calc(n,k,p):
    n=integer(n,1,100000);k=integer(k,0,n);probability(p);positive(p,1-p)
    ph=F(k,n);v=ph*(1-ph)/n;v0=p*(1-p)/n
    return ph,v,v0,(ph-p)**2/v0
MODELS=(model('independent bernoulli observations summarized by sample size and success count',{'n':scalar('sample size'),'k':scalar('success count'),'p':scalar('null success probability')},'binomial_wald_plug_in_variance','Use binomial likelihood plug-in and null variance and squared standardized statistic.',calc,(('maximum likelihood probability', 'rate', False), ('estimated proportion variance', 'number', False), ('null proportion variance', 'number', False), ('squared null standardized statistic', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
