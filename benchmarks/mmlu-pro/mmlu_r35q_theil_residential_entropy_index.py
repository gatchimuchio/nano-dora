# SPDX-License-Identifier: Apache-2.0
"""Theil H compares population-wide binary group entropy to population-weighted within-district entropy."""
from mmlu_r35q_support import *
def calc(a,b):
    matching(a,b);nonnegative(*a,*b);p=sum(a);q=sum(b);positive(p,q);t=p+q
    if any(x+y<=0 for x,y in zip(a,b)):raise ValueError("nonempty districts")
    def H(z):
        z=float(z);return -sum(v*math.log(v) for v in (z,1-z) if v>0)
    E=H(p/t);D=sum(float((x+y)/t)*H(x/(x+y)) for x,y in zip(a,b))
    return E,D,E-D,(E-D)/E
MODELS=(model('abstract binary groups across exhaustive districts using normalized entropy segregation index',{'a':vec('first group district population vector'),'b':vec('second group district population vector')},'theil_residential_entropy_index','Theil H compares population-wide binary group entropy to population-weighted within-district entropy.',calc,
(('region group entropy natural units', 'number', True), ('within district average group entropy natural units', 'number', True), ('between district group entropy natural units', 'number', True), ('theil normalized segregation index', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
