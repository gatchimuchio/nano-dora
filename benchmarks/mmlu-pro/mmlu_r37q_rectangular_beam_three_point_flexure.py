# SPDX-License-Identifier: Apache-2.0
"""Compute second moment, maximum bending stress and center deflection under central point force."""
from mmlu_r37q_support import *
def calc(L,F0,b,h,E):
    positive(L,b,h,E);nonnegative(F0);I=b*h**3/12;M=F0*L/4
    return I,M,M*h/(2*I),F0*L**3/(48*E*I)
MODELS=(model('simply supported rectangular beam with centered point load in small deflection elasticity',{'L':scalar('support separation'),'F0':scalar('central transverse force magnitude'),'b':scalar('rectangular breadth'),'h':scalar('rectangular depth'),'E':scalar('young modulus')},'rectangular_beam_three_point_flexure','Compute second moment, maximum bending stress and center deflection under central point force.',calc,(('second moment of area', 'number', False), ('maximum bending moment', 'number', False), ('maximum surface bending stress', 'number', False), ('center deflection magnitude', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
