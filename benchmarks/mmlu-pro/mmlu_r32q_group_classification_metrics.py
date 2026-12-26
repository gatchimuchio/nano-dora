# SPDX-License-Identifier: Apache-2.0
"""Binary classifier group disparity metrics and exact decomposition."""
from mmlu_r32q_support import *
def disparities(A,B):
    if len(A)!=4 or len(B)!=4:raise ValueError("four cells per group")
    a,b,c,d=ints(A);e,f,g,h=ints(B)
    positive(sum(A),sum(B),a+c,e+g,b+d,f+h)
    prA=F(a+b,sum(A));prB=F(e+f,sum(B))
    tprA=F(a,a+c);tprB=F(e,e+g)
    fpA=F(b,b+d);fpB=F(f,f+h)
    accA=F(a+d,sum(A));accB=F(e+h,sum(B))
    if prB==0:raise ValueError("undefined demographic parity ratio")
    return prA-prB,prA/prB,tprA-tprB,fpA-fpB,accA-accB
MODELS=(model(r"binary classifier disparity comparison with confusion cell order true positives false positives false negatives true negatives",{"A":vec("group a confusion counts"),"B":vec("group b confusion counts")},"group_disparity","Positive rates, true-positive rates, false-positive rates and accuracy are compared by group.",disparities,(
("demographic parity difference a minus b","rate",False),("positive prediction rate ratio a over b","number",False),("equal opportunity true positive rate difference a minus b","rate",False),("false positive rate difference a minus b","rate",False),("accuracy difference a minus b","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
