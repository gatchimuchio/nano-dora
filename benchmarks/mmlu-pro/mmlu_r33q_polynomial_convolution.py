# SPDX-License-Identifier: Apache-2.0
"""Coefficient convolution with exact polynomial evaluation."""
from mmlu_r33q_support import *
def calc(a,b,x,k):
    if len(a)+len(b)>50 or not a[-1] or not b[-1]:raise ValueError("canonical polynomial")
    c=[F(0)]*(len(a)+len(b)-1)
    for i,u in enumerate(a):
        for j,v in enumerate(b):c[i+j]=bounded(c[i+j]+u*v)
    k=integer(k,0,len(c)-1)
    return tuple(c),sum(c),c[k],len(c)-1,sum(v*x**i for i,v in enumerate(c))
MODELS=(model('polynomial product with ascending coefficient vectors',{"a":vec("first polynomial coefficients"),"b":vec("second polynomial coefficients"),"x":scalar("evaluation point"),"k":scalar("specified degree")},'polynomial_convolution','Coefficient convolution with exact polynomial evaluation.',calc,
(('product coefficients', 'vector', False), ('sum of product coefficients', 'number', False), ('coefficient of specified degree', 'number', False), ('degree of product', 'number', False), ('product evaluated at evaluation point', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
