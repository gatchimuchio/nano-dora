# SPDX-License-Identifier: Apache-2.0
"""Ideal elastic Euler critical load computed from effective length, section stiffness and radius of gyration."""
from mmlu_r34q_support import *
def calc(l,k,E,I,A,p):
    positive(l,k,E,I,A,p);le=k*l;r=sqrt(I/A);crit=math.pi**2*float(E*I/le**2)
    return le,r,le/r,crit,crit/float(A),crit/float(p)
MODELS=(model('theoretical euler elastic column buckling with effective length factor and consistent units',{'l':scalar('unbraced length'),'k':scalar('effective length factor'),'E':scalar('young modulus'),'I':scalar('second area moment'),'A':scalar('cross sectional area'),'p':scalar('specified compressive comparison load')},'ideal_euler_column','Ideal elastic Euler critical load computed from effective length, section stiffness and radius of gyration.',calc,
(('effective length', 'number', False), ('section radius of gyration', 'number', True), ('effective slenderness ratio', 'number', True), ('ideal elastic buckling load', 'number', True), ('ideal elastic critical stress', 'number', True), ('critical to comparison load ratio', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
