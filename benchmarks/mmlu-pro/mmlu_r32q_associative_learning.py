# SPDX-License-Identifier: Apache-2.0
"""Trial-wise single cue delta-rule learning and extinction."""
from mmlu_r32q_support import *
def learning(v,k,l):
    probability(k);probability(*l);probability(v)
    if len(l)>200:raise ValueError("trial count")
    state=[];err=[]
    for x in l:
        e=x-v;err.append(e);v=bounded(v+k*e);state.append(v)
    return v,tuple(state),tuple(err),sum(abs(e) for e in err),len(l)
MODELS=(model(r"single-cue rescorla wagner associative learning with fixed learning rate and ordered target strengths",{"v":scalar("initial associative strength"),"k":rate("learning rate"),"l":vec("successive target strengths")},"associative_delta","Each trial updates strength by learning rate times signed prediction error.",learning,(
("final associative strength","number",False),("post-trial strength vector","vector",False),("pre-update prediction error vector","vector",False),("sum of absolute prediction errors","number",False),("number of trials","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
