# SPDX-License-Identifier: Apache-2.0
"""Bayesian measurement update separates posterior mastery after observation from later learning transition."""
from mmlu_r35q_support import *
def calc(p,g,s,t,a):
    probability(p,g,s,t);a=integer(a,0,1);L1=(1-s if a else s);L0=(g if a else 1-g);z=p*L1+(1-p)*L0;positive(z);q=p*L1/z;n=q+(1-q)*t
    return z,q,n,n*(1-s)+(1-n)*g,(1-q)*t
MODELS=(model('abstract two state mastery learner with one noisy assessment then learning transition and no forgetting',{'p':rate('prior mastery probability'),'g':rate('probability correct response when unmastered'),'s':rate('probability incorrect response when mastered'),'t':rate('learning transition probability'),'a':scalar('observed response binary correct indicator')},'bayesian_knowledge_tracing_step','Bayesian measurement update separates posterior mastery after observation from later learning transition.',calc,
(('probability of observed response', 'rate', False), ('mastery posterior probability before learning', 'rate', False), ('mastery probability after learning transition', 'rate', False), ('predictive correct probability next assessment', 'rate', False), ('additional mastery from learning transition', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
