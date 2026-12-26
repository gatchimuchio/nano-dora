# SPDX-License-Identifier: Apache-2.0
"""Moments of sum of normal and exponential variables; independent cumulants determine variance and skewness."""
from mmlu_r34q_support import *
def calc(m,s,t):
    positive(s,t);v=s*s+t*t;sd=sqrt(v)
    return m+t,v,sd,2*t**3/(v*sd),6*t**4/v**2
MODELS=(model('ex gaussian response time distribution with independent gaussian and exponential summands',{'m':scalar('gaussian location parameter'),'s':scalar('gaussian standard deviation'),'t':scalar('exponential mean parameter')},'exgaussian_moments','Moments of sum of normal and exponential variables; independent cumulants determine variance and skewness.',calc,
(('response time distribution mean', 'number', False), ('response time distribution variance', 'number', False), ('response time distribution standard deviation', 'number', True), ('response time distribution skewness', 'number', True), ('response time distribution excess kurtosis', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
