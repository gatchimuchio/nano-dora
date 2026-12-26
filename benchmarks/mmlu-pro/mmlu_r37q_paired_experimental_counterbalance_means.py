# SPDX-License-Identifier: Apache-2.0
"""Compute within-subject differences, mean effect and sample variance from paired observations."""
from mmlu_r37q_support import *
def calc(a,b):
    matching(a,b);d=tuple(y-x for x,y in zip(a,b));mu=mean(d);v0=samplevar(d)
    return d,mu,v0,v0/len(d)
MODELS=(model('paired experiment with outcomes from two conditions in equal subject vectors',{'a':vec('first condition scores vector'),'b':vec('second condition scores vector')},'paired_experimental_counterbalance_means','Compute within-subject differences, mean effect and sample variance from paired observations.',calc,(('paired difference vector second minus first', 'vector', False), ('mean paired difference', 'number', False), ('sample variance of paired differences', 'number', False), ('estimated variance of mean paired difference', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
