# SPDX-License-Identifier: Apache-2.0
"""Finite abstract loss distribution and capped layer payment."""
from mmlu_r32q_support import *
def layer(x,p,d,l):
    matching(x,p);total_prob(p);nonnegative(*x,d,l);positive(l)
    z=tuple(min(max(v-d,0),l) for v in x);e=dot(z,p)
    return e,dot(x,p)-e,dot(p,tuple((v-e)**2 for v in z)),sum(w for w,v in zip(p,z) if v>0),sum(w for w,v in zip(p,z) if v==l)
MODELS=(model(r"finite insurance loss distribution with a per-loss deductible and maximum payment limit without coinsurance",{"x":vec("loss amounts"),"p":vec("loss probabilities"),"d":scalar("deductible"),"l":scalar("payment limit")},"insurance_layer","Apply layer payment min(max(loss-deductible,0),limit) before computing moments.",layer,(
("expected insurer payment","number",False),("expected insured retained loss","number",False),("variance of insurer payment","number",False),("probability of positive insurer payment","rate",False),("probability of payment at the limit","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
