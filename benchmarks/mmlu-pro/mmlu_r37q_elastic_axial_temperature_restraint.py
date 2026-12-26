# SPDX-License-Identifier: Apache-2.0
"""Constrain total axial strain to zero, compute signed stress, reaction and free expansion."""
from mmlu_r37q_support import *
def calc(E,a,d,A,L):
    positive(E,A,L);nonnegative(a);e=a*d;sig=-E*e
    return e,sig,sig*A,e*L,sig*sig*A*L/(2*E)
MODELS=(model('uniform axial rod held between fixed rigid supports with thermal expansion and no mechanical external axial load',{'E':scalar('young modulus'),'a':scalar('linear expansion coefficient'),'d':scalar('signed temperature change'),'A':scalar('cross sectional area'),'L':scalar('unrestrained reference length')},'elastic_axial_temperature_restraint','Constrain total axial strain to zero, compute signed stress, reaction and free expansion.',calc,(('unconstrained thermal strain', 'number', False), ('signed tensile positive axial stress', 'number', False), ('signed axial force', 'number', False), ('unconstrained length change', 'number', False), ('elastic strain energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
