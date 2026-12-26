# SPDX-License-Identifier: Apache-2.0
"""Relate calorimeter heat to reaction internal energy and enthalpy with given gaseous stoichiometric mole change."""
from mmlu_r36q_support import *
def calc(C,dT,n,R,T,dg):
    positive(C,n,R,T);q=C*dT;u=-q/n
    return q,-q,u,u+dg*R*T
MODELS=(model('ideal calibrated constant volume reaction calorimeter with no heat leakage or other work and ideal gas mole change correction',{'C':scalar('total calorimeter heat capacity'),'dT':scalar('signed calorimeter temperature change'),'n':scalar('reaction amount in moles'),'R':scalar('gas constant consistent units'),'T':scalar('absolute reference temperature'),'dg':scalar('signed net gas mole change per mole reaction')},'bomb_calorimeter_reaction_energy','Relate calorimeter heat to reaction internal energy and enthalpy with given gaseous stoichiometric mole change.',calc,
(('calorimeter heat', 'number', False), ('reaction sample internal energy change', 'number', False), ('molar reaction internal energy', 'number', False), ('molar reaction enthalpy change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
