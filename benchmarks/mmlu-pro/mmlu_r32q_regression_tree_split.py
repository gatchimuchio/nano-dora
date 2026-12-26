# SPDX-License-Identifier: Apache-2.0
"""Exact squared-error split improvement for numeric predictors."""
from mmlu_r32q_support import *
def split(x,y,t):
    matching(x,y)
    left=tuple(v for a,v in zip(x,y) if a<=t);right=tuple(v for a,v in zip(x,y) if a>t)
    ml,mr=mean(left),mean(right)
    before=sumsq(y);after=sumsq(left)+sumsq(right)
    return ml,mr,after,before-after,F(len(left),len(x))
MODELS=(model(r"regression tree leaf split on numeric predictor with left side defined by less than or equal threshold using squared error",{"x":vec("predictor vector"),"y":vec("response vector"),"t":scalar("split threshold")},"regression_tree","Leaf means minimize within-leaf squared residuals; measure before-minus-after error.",split,(
("left leaf predicted mean","number",False),("right leaf predicted mean","number",False),("post-split residual sum of squares","number",False),("reduction in residual sum of squares","number",False),("proportion of observations in left leaf","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
