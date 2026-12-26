# SPDX-License-Identifier: Apache-2.0
"""Use Darcy Weisbach and local loss coefficients with common dynamic pressure."""
from mmlu_r37q_support import *
def calc(L,D,f,K,rho,v0,g):
    positive(L,D,rho,g);nonnegative(f,v0,*K);a=f*L/D;b=sum(K);q=rho*v0*v0/2
    return a*q,b*q,(a+b)*q,(a+b)*q/(rho*g)
MODELS=(model('steady incompressible constant diameter duct with darcy friction and minor head loss coefficients',{'L':scalar('duct length'),'D':scalar('duct diameter'),'f':scalar('darcy friction factor'),'K':vec('minor loss coefficient vector'),'rho':scalar('fluid density'),'v0':scalar('flow speed'),'g':scalar('gravitational acceleration')},'series_duct_minor_major_loss','Use Darcy Weisbach and local loss coefficients with common dynamic pressure.',calc,(('major pressure loss', 'number', False), ('minor pressure loss', 'number', False), ('total pressure loss', 'number', False), ('total head loss', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
