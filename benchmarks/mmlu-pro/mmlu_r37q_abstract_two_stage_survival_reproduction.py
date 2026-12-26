# SPDX-License-Identifier: Apache-2.0
"""Apply one projection step to the two-component population abundance vector."""
from mmlu_r37q_support import *
def calc(J,A,sJ,sA,f):
    nonnegative(J,A,f);probability(sJ,sA);positive(J+A);j=f*A;a=sJ*J+sA*A;positive(j+a)
    return j,a,j+a,(j+a)/(J+A),j/(j+a)
MODELS=(model('two stage population with juvenile survival to adulthood and adult survival retention plus adult offspring',{'J':scalar('initial juvenile abundance'),'A':scalar('initial adult abundance'),'sJ':scalar('juvenile survival fraction'),'sA':scalar('adult survival fraction'),'f':scalar('new juveniles per adult at census')},'abstract_two_stage_survival_reproduction','Apply one projection step to the two-component population abundance vector.',calc,(('next juvenile abundance', 'number', False), ('next adult abundance', 'number', False), ('next total abundance', 'number', False), ('one step population ratio', 'number', False), ('next juvenile fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
