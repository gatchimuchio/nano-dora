# SPDX-License-Identifier: Apache-2.0
"""Apply continuity and lossless Bernoulli equation, retaining elevation sign."""
from mmlu_r37q_support import *
def calc(A,B,Q,rho,g,z):
    positive(A,B,Q,rho,g);u=Q/A;v=Q/B;dp=rho*((u*u-v*v)/2-g*z)
    return u,v,dp,dp/(rho*g)
MODELS=(model('steady incompressible inviscid flow through two sections with known elevation and area',{'A':scalar('first area'),'B':scalar('second area'),'Q':scalar('positive volumetric flow'),'rho':scalar('fluid density'),'g':scalar('gravitational acceleration'),'z':scalar('second minus first elevation')},'fluid_bernoulli_two_sections','Apply continuity and lossless Bernoulli equation, retaining elevation sign.',calc,(('first section speed', 'number', False), ('second section speed', 'number', False), ('second minus first static pressure', 'number', False), ('second minus first static pressure head', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
