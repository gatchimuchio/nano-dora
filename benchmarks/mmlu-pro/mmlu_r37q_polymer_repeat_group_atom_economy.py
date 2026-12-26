# SPDX-License-Identifier: Apache-2.0
"""Perform stoichiometric mass balance for repeat unit and atom economy, not yield prediction."""
from mmlu_r37q_support import *
def calc(a,b,e,k):
    matching(a,b);positive(*a,e);b=ints(b,0,1000);k=integer(k,0,1000);total=dot(a,b);loss=e*k;positive(total,total-loss)
    return total,loss,total-loss,(total-loss)/total
MODELS=(model('formal condensation repeat accounting with specified reactant and eliminated molecule molar masses',{'a':vec('per repeat reactant molar mass vector'),'b':vec('per repeat reactant multiplicity vector'),'e':scalar('eliminated molecule molar mass'),'k':scalar('per repeat eliminated molecule count')},'polymer_repeat_group_atom_economy','Perform stoichiometric mass balance for repeat unit and atom economy, not yield prediction.',calc,(('gross reactant repeat molar mass', 'number', False), ('eliminated molar mass per repeat', 'number', False), ('ideal retained repeat molar mass', 'number', False), ('ideal atom economy mass fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
