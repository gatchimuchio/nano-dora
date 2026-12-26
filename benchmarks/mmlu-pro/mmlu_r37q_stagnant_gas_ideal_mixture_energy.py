# SPDX-License-Identifier: Apache-2.0
"""Use mole-weighted capacity and ideal gas equation for mixture pressure and gamma."""
from mmlu_r37q_support import *
def calc(n,cv,R,T,vol):
    matching(n,cv);nonnegative(*n);positive(*cv,R,T,vol);nt=sum(n);positive(nt);C=dot(n,cv)
    return tuple(x/nt for x in n),nt*R*T/vol,C,C+nt*R,(C+nt*R)/C
MODELS=(model('ideal gas mixture with explicit mole numbers and molar heat capacities at constant volume',{'n':vec('component mole amounts'),'cv':vec('component molar constant volume heat capacities'),'R':scalar('universal gas constant'),'T':scalar('absolute temperature'),'vol':scalar('container volume')},'stagnant_gas_ideal_mixture_energy','Use mole-weighted capacity and ideal gas equation for mixture pressure and gamma.',calc,(('component mole fraction vector', 'vector', False), ('mixture pressure', 'number', False), ('total constant volume heat capacity', 'number', False), ('total constant pressure heat capacity', 'number', False), ('mixture heat capacity ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
