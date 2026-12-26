# SPDX-License-Identifier: Apache-2.0
"""Divided differences and exact polynomial evaluation plus derivative."""
from mmlu_r36q_support import *
def calc(x,y,t):
    if len(x)!=3 or len(y)!=3:raise ValueError("three nodes")
    distinct(x);a=(y[1]-y[0])/(x[1]-x[0]);b=(y[2]-y[1])/(x[2]-x[1]);c=(b-a)/(x[2]-x[0])
    return a,c,y[0]+a*(t-x[0])+c*(t-x[0])*(t-x[1]),a+c*(2*t-x[0]-x[1])
MODELS=(model('quadratic interpolant through three distinct scalar nodes in newton form',{'x':vec('ordered node coordinates'),'y':vec('corresponding data values'),'t':scalar('target coordinate')},'newton_three_point_divided_difference','Divided differences and exact polynomial evaluation plus derivative.',calc,
(('first divided difference', 'number', False), ('second divided difference', 'number', False), ('interpolated value', 'number', False), ('interpolant derivative', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
