# SPDX-License-Identifier: Apache-2.0
"""Apply explicitly stated marginal bracket schedule to each portion of tax base."""
from mmlu_r36q_support import *
def calc(x,b,r):
    nonnegative(x);matching(b,r);ordered(b);distinct(b);probability(*r)
    if b[0]!=0:raise ValueError("zero first threshold")
    z=tuple(max(0,min(x,b[i+1])-v) if i+1<len(b) else max(0,x-v) for i,v in enumerate(b));l=dot(z,r)
    positive(x)
    return z,l,x-l,l/x,r[max(i for i,v in enumerate(b) if x>=v)]
MODELS=(model('hypothetical fully specified marginal block levy with nonnegative tax base and rates per ascending threshold no other rules',{'x':cash('nonnegative assessment base'),'b':vec('ascending bracket lower thresholds starting at zero'),'r':vec('marginal levy rate per bracket')},'stipulated_progressive_bracket_levy','Apply explicitly stated marginal bracket schedule to each portion of tax base.',calc,
(('assessment base allocated per bracket vector', 'vector', False), ('total stipulated levy', 'number', False), ('remaining assessment base after levy', 'number', False), ('average levy rate', 'rate', False), ('marginal levy rate at assessment base for additional amount', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
