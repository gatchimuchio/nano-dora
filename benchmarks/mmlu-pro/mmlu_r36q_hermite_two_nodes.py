# SPDX-License-Identifier: Apache-2.0
"""Hermite cubic determined by endpoint values and derivatives, evaluated on normalized coordinate."""
from mmlu_r36q_support import *
def calc(y0,y1,d0,d1,t):
    probability(t);a=2*y0-2*y1+d0+d1;b=3*y1-3*y0-2*d0-d1
    return a*t**3+b*t*t+d0*t+y0,3*a*t*t+2*b*t+d0,6*a*t+2*b,(y0+y1)/2+(d0-d1)/12
MODELS=(model('cubic hermite interpolation on a single unit interval',{'y0':scalar('left endpoint value'),'y1':scalar('right endpoint value'),'d0':scalar('left endpoint derivative'),'d1':scalar('right endpoint derivative'),'t':scalar('normalized evaluation coordinate')},'hermite_two_nodes','Hermite cubic determined by endpoint values and derivatives, evaluated on normalized coordinate.',calc,
(('interpolated value', 'number', False), ('interpolant first derivative', 'number', False), ('interpolant second derivative', 'number', False), ('integral over unit interval', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
