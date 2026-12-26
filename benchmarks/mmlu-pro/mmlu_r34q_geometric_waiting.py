# SPDX-License-Identifier: Apache-2.0
"""Geometric moments and tail probabilities on support starting at one."""
from mmlu_r34q_support import *
def calc(p,k):
    probability(p);positive(p);k=integer(k,1,1000)
    return 1/p,(1-p)/(p*p),p*(1-p)**(k-1),1-(1-p)**k,(1-p)**k
MODELS=(model('independent bernoulli repeated trials with geometric waiting time counted including success',{'p':rate('per trial success probability'),'k':scalar('specified waiting trial count')},'geometric_waiting','Geometric moments and tail probabilities on support starting at one.',calc,
(('mean waiting trial count', 'number', False), ('variance of waiting trial count', 'number', False), ('probability of exactly specified waiting count', 'rate', False), ('probability of success by specified trial', 'rate', False), ('probability of no success by specified trial', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
