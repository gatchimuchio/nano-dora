# SPDX-License-Identifier: Apache-2.0
"""Explicit simple hypothesis likelihood ratio and posterior odds for success counts."""
from mmlu_r33q_support import *
def calc(n,k,p0,p1,o):
    n=integer(n,1,250);k=integer(k,0,n);positive(o,p0,p1,1-p0,1-p1)
    a,b=choose_prob(n,k,p0),choose_prob(n,k,p1);ratio=b/a;odds=o*ratio
    return a,b,ratio,odds,odds/(1+odds)
MODELS=(model('two simple bernoulli hypotheses from independent trial counts',{"n":scalar("trial count"),"k":scalar("success count"),"p0":rate("null success probability"),"p1":rate("alternative success probability"),"o":scalar("prior odds of alternative to null")},'bernoulli_hypothesis_odds','Explicit simple hypothesis likelihood ratio and posterior odds for success counts.',calc,
(('likelihood of observed count under null', 'number', False), ('likelihood of observed count under alternative', 'number', False), ('likelihood ratio alternative to null', 'number', False), ('posterior odds of alternative to null', 'number', False), ('posterior probability of alternative', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
