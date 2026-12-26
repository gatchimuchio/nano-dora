# SPDX-License-Identifier: Apache-2.0
"""Paired contrast, variance, standard error and paired t statistic."""
from mmlu_r32q_support import *
def paired(a,b):
    matching(a,b)
    if len(a)<2:raise ValueError("paired sample")
    d=tuple(x-y for x,y in zip(a,b));v=samplevar(d);positive(v)
    se=sqrt(v/len(d))
    return mean(d),v,se,mean(d)/se,cov(a,b),len(d)-1
MODELS=(model(r"paired measurements with differences defined as first minus second",{"a":vec("first measurements"),"b":vec("second measurements")},"paired_contrasts","Calculate each subject difference before sampling statistics.",paired,(
("mean paired difference","number",False),("unbiased variance of paired differences","number",False),("standard error of mean difference","number",True),("paired t statistic testing zero difference","number",True),("sample covariance of the paired measurements","number",False),("degrees of freedom","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
