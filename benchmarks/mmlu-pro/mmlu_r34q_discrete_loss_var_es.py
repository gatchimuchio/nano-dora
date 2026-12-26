# SPDX-License-Identifier: Apache-2.0
"""Lower quantile at confidence and exact average of worst one-minus-confidence probability mass including partial tied boundary."""
from mmlu_r34q_support import *
def calc(x,p,a):
    matching(x,p);total_prob(p);nonnegative(*x)
    if not 0<a<1:raise ValueError("interior confidence")
    d={}
    for z,w in zip(x,p):
        if w:d[z]=d.get(z,F(0))+w
    q=F(0);cum=F(0)
    for z,w in sorted(d.items()):
        cum+=w
        if cum>=a:q=z;break
    tail=1-a;remain=tail;cost=F(0)
    for z,w in sorted(d.items(),reverse=True):
        taken=min(remain,w);cost+=taken*z;remain-=taken
        if not remain:break
    mu=dot(x,p)
    return q,cost/tail,mu,sum(w for z,w in d.items() if z>q),sum(w for z,w in d.items() if z>=q)
MODELS=(model('finite discrete loss distribution upper tail risk with quantile cutoff and fractional boundary mass',{'x':vec('loss outcomes'),'p':vec('corresponding outcome probabilities'),'a':rate('confidence probability')},'discrete_loss_var_es','Lower quantile at confidence and exact average of worst one-minus-confidence probability mass including partial tied boundary.',calc,
(('lower loss quantile at confidence', 'number', False), ('expected loss in worst tail of specified probability mass', 'number', False), ('unconditional mean loss', 'number', False), ('strict probability of loss above quantile', 'rate', False), ('probability of loss at or above quantile', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
