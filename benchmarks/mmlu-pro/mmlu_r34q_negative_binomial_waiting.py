# SPDX-License-Identifier: Apache-2.0
"""Negative binomial total-trial waiting moments and point probabilities."""
from mmlu_r34q_support import *
def calc(p,r,n):
    probability(p);positive(p);r=integer(r,1,200);n=integer(n,r,500)
    exact=math.comb(n-1,r-1)*p**r*(1-p)**(n-r)
    cumulative=sum(choose_prob(n,k,p) for k in range(r,n+1))
    return r/p,r*(1-p)/p**2,r*(1-p)/p,exact,cumulative
MODELS=(model('independent bernoulli trials waiting for specified success number including terminal success',{'p':rate('trial success probability'),'r':scalar('required success count'),'n':scalar('specified total trial count')},'negative_binomial_waiting','Negative binomial total-trial waiting moments and point probabilities.',calc,
(('mean total trials', 'number', False), ('variance of total trials', 'number', False), ('mean failures before completion', 'number', False), ('probability of completion on specified trial', 'rate', False), ('probability of completion by specified trial', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
