# SPDX-License-Identifier: Apache-2.0
"""Linear type-7 sample quantiles and Tukey interquartile fences."""
from mmlu_r33q_support import *
def calc(x,p):
    probability(p);x=sorted(x)
    if len(x)<2 or len(x)>200:raise ValueError("sample")
    def q(t):
        h=(len(x)-1)*t;i=int(h)
        return x[i]+(h-i)*(x[min(i+1,len(x)-1)]-x[i])
    q1,q2,q3=q(F(1,4)),q(F(1,2)),q(F(3,4));d=q3-q1
    return q(p),q2,d,q1-F(3,2)*d,q3+F(3,2)*d
MODELS=(model('type seven linearly interpolated empirical quantile model',{"x":vec("sample values"),"p":rate("target probability")},'type7_quantiles','Linear type-7 sample quantiles and Tukey interquartile fences.',calc,
(('target quantile', 'number', False), ('median', 'number', False), ('interquartile range', 'number', False), ('lower tukey fence', 'number', False), ('upper tukey fence', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
