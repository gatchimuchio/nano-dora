# SPDX-License-Identifier: Apache-2.0
"""Momentum conservation across a hydraulic jump gives conjugate depth and energy loss."""
from mmlu_r34q_support import *
def calc(g,y,v):
    positive(g,y,v);f2=v*v/(g*y)
    if f2<=1:raise ValueError("supercritical required")
    d=y*(sqrt(1+8*f2)-1)/2;q=v*y;u=q/d;loss=(d-y)**3/(4*y*d)
    return f2,d,u,q,loss,d+u*u/(2*g)
MODELS=(model('ideal stationary hydraulic jump in a horizontal rectangular channel with upstream supercritical flow',{'g':scalar('gravitational acceleration'),'y':scalar('upstream depth'),'v':scalar('upstream mean velocity')},'hydraulic_jump_rectangular','Momentum conservation across a hydraulic jump gives conjugate depth and energy loss.',calc,
(('upstream froude number squared', 'number', False), ('conjugate downstream depth', 'number', True), ('downstream mean velocity', 'number', True), ('unit width discharge', 'number', False), ('specific energy loss', 'number', True), ('downstream specific energy', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
