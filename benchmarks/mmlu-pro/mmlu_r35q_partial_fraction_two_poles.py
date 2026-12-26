# SPDX-License-Identifier: Apache-2.0
"""Partial fractions with two distinct real simple poles for linear numerator."""
from mmlu_r35q_support import *
def calc(a,b,p,q,x):
    if p==q or x in (p,q):raise ValueError("distinct poles and finite evaluation")
    u=(a*p+b)/(p-q);v=(a*q+b)/(q-p);z=u/(x-p)+v/(x-q)
    return u,v,z,-u/(x-p)**2-v/(x-q)**2,u+v
MODELS=(model('proper rational function with two distinct linear poles and monic denominator',{'a':scalar('numerator linear coefficient'),'b':scalar('numerator constant coefficient'),'p':scalar('first pole coordinate'),'q':scalar('second pole coordinate'),'x':scalar('evaluation coordinate')},'partial_fraction_two_poles','Partial fractions with two distinct real simple poles for linear numerator.',calc,
(('first partial fraction numerator', 'number', False), ('second partial fraction numerator', 'number', False), ('rational function value', 'number', False), ('rational function derivative', 'number', False), ('sum of residues', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
