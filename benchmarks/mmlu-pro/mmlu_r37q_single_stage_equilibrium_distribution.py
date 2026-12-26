# SPDX-License-Identifier: Apache-2.0
"""Solve equilibrium partition and mass conservation for both concentrations and extraction yield."""
from mmlu_r37q_support import *
def calc(K,a,b,m0):
    nonnegative(K,m0);positive(a,b);ca=m0/(a+K*b);co=K*ca
    return ca,co,co*b, K*b/(a+K*b)
MODELS=(model('single equilibrium contact between immiscible solvent phases for dilute nonreacting solute',{'K':scalar('organic to aqueous concentration distribution coefficient'),'a':scalar('aqueous phase volume'),'b':scalar('organic phase volume'),'m0':scalar('total solute mass')},'single_stage_equilibrium_distribution','Solve equilibrium partition and mass conservation for both concentrations and extraction yield.',calc,(('aqueous equilibrium concentration', 'number', False), ('organic equilibrium concentration', 'number', False), ('organic solute mass', 'number', False), ('extracted mass fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
