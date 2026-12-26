# SPDX-License-Identifier: Apache-2.0
"""Use a Leslie-style census update with no oldest-class retention."""
from mmlu_r37q_support import *
def calc(a,f,s0):
    matching(a,f);nonnegative(*a,*f);probability(*s0)
    if len(a)<2 or len(s0)!=len(a)-1:raise ValueError("leslie dimension")
    positive(sum(a));b=(dot(a,f),)+tuple(a[i]*s0[i] for i in range(len(s0)))
    return b,b[0],sum(b),sum(b)/sum(a)
MODELS=(model('age structured population with age specific fecundities and survival through each interval except last',{'a':vec('abundance by increasing age class'),'f':vec('offspring per age class vector'),'s0':vec('survival transition probabilities vector')},'linear_age_structured_fecundity','Use a Leslie-style census update with no oldest-class retention.',calc,(('next age class population vector', 'vector', False), ('newly produced first class abundance', 'number', False), ('next total population', 'number', False), ('next to current population ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
