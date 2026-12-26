# SPDX-License-Identifier: Apache-2.0
"""Solve symmetric best response price and profits under a positive own-price effect greater than substitution effect."""
from mmlu_r36q_support import *
def calc(a,b,d,c):
    positive(a,b);nonnegative(d,c)
    if d>=b:raise ValueError("own price effect")
    p=(a+b*c)/(2*b-d);q=a-(b-d)*p
    positive(q,p-c)
    return p,q,(p-c)*q,2*q
MODELS=(model('two symmetric differentiated firms simultaneously choosing price with linear demand and constant marginal costs interior solution',{'a':scalar('firm demand intercept'),'b':scalar('own price demand slope magnitude'),'d':scalar('rival price positive demand coefficient'),'c':scalar('constant common marginal cost')},'differentiated_bertrand_symmetric','Solve symmetric best response price and profits under a positive own-price effect greater than substitution effect.',calc,
(('symmetric equilibrium price', 'number', False), ('quantity per firm', 'number', False), ('operating profit per firm', 'number', False), ('combined market quantity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
