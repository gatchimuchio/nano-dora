# SPDX-License-Identifier: Apache-2.0
"""Compute interaction equations, per capita rates and nontrivial coexistence stationary populations."""
from mmlu_r34q_support import *
def calc(a,b,c,d,x,y):
    positive(a,b,c,d,x,y)
    u=a-b*y;v=d*x-c
    return x*u,y*v,u,v,c/d,a/b
MODELS=(model('ideal undamped two species lotka volterra predator prey population model in abstract units',{'a':scalar('prey intrinsic growth coefficient'),'b':scalar('prey loss encounter coefficient'),'c':scalar('predator intrinsic mortality coefficient'),'d':scalar('predator gain encounter coefficient'),'x':scalar('current prey abundance'),'y':scalar('current predator abundance')},'lotka_volterra_predation','Compute interaction equations, per capita rates and nontrivial coexistence stationary populations.',calc,
(('current prey abundance rate', 'number', False), ('current predator abundance rate', 'number', False), ('current prey per capita growth rate', 'number', False), ('current predator per capita growth rate', 'number', False), ('nonzero equilibrium prey abundance', 'number', False), ('nonzero equilibrium predator abundance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
