# SPDX-License-Identifier: Apache-2.0
"""Integrate height decrease proportional to square root height with fixed positive area and discharge coefficient; empty tank floor."""
from mmlu_r34q_support import *
def calc(A,a,g,c,h,t):
    positive(A,a,g,c,h);nonnegative(t);probability(c)
    if a>=A:raise ValueError("small aperture model")
    s=sqrt(h);k=c*a*sqrt(2*g)/(2*A);e=s/k;r=max(0,s-k*t);d=r*r
    return e,d,A*d,A*(h-d),c*a*sqrt(2*g)*r
MODELS=(model('ideal gravity drained constant area vessel with quasi steady torricelli discharge in consistent units',{'A':scalar('vessel cross sectional area'),'a':scalar('discharge aperture area'),'g':scalar('gravitational acceleration'),'c':rate('constant discharge coefficient'),'h':scalar('initial liquid depth'),'t':scalar('elapsed time')},'constant_area_tank_drain','Integrate height decrease proportional to square root height with fixed positive area and discharge coefficient; empty tank floor.',calc,
(('ideal emptying time', 'number', True), ('liquid depth at elapsed time', 'number', True), ('remaining liquid volume', 'number', True), ('discharged liquid volume', 'number', True), ('volume discharge rate at elapsed time', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
