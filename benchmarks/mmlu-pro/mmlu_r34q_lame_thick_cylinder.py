# SPDX-License-Identifier: Apache-2.0
"""Lamé stresses A minus or plus B over squared radius; pressure boundary conditions."""
from mmlu_r34q_support import *
def calc(a,b,p,q,r):
    positive(a,b);nonnegative(p,q)
    if not a<b or not a<=r<=b:raise ValueError("radius")
    A=(p*a*a-q*b*b)/(b*b-a*a);B=a*a*b*b*(p-q)/(b*b-a*a)
    return A,B,A-B/r**2,A+B/r**2,A+B/a**2,A-B/a**2
MODELS=(model('theoretical elastic thick circular cylinder under radial pressure with tensile stress positive',{'a':scalar('inner radius'),'b':scalar('outer radius'),'p':scalar('inner applied pressure'),'q':scalar('outer applied pressure'),'r':scalar('evaluation radius')},'lame_thick_cylinder','Lamé stresses A minus or plus B over squared radius; pressure boundary conditions.',calc,
(('constant stress term', 'number', False), ('inverse square coefficient', 'number', False), ('radial stress at evaluation radius', 'number', False), ('hoop stress at evaluation radius', 'number', False), ('inner surface hoop stress', 'number', False), ('inner surface radial stress', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
