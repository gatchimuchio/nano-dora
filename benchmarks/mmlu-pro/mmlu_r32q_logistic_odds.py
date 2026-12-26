# SPDX-License-Identifier: Apache-2.0
"""Binary logistic model from explicit coefficients and predictors."""
from mmlu_r32q_support import *
def logistic(a,b,x,d):
    matching(b,x,d)
    z=a+dot(b,x);dz=dot(b,d)
    if max(abs(z),abs(dz),abs(z+dz))>40:raise ValueError("bounded logistic")
    o=math.exp(float(z));r=math.exp(float(dz));o2=o*r
    return z,o,o/(1+o),r,o2/(1+o2)-o/(1+o)
MODELS=(model(r"binary logistic regression with logit link and additive predictor changes",{"a":scalar("intercept"),"b":vec("coefficient vector"),"x":vec("predictor vector"),"d":vec("predictor change vector")},"logistic_odds","Linear predictor and exponential odds; logistic link yields probabilities.",logistic,(
("initial log odds","number",False),("initial odds","number",True),("initial predicted probability","rate",True),("odds ratio after change","number",True),("predicted probability change","number",True))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
