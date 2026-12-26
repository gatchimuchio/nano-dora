# SPDX-License-Identifier: Apache-2.0
"""Conserve solute fraction at each replacement using the same total volume."""
from mmlu_r37q_support import *
def calc(V0,c,a):
    positive(V0);nonnegative(c,*a)
    if not a or any(x>V0 for x in a):raise ValueError("aliquot exceeds vessel")
    C=c;trace=[]
    for x in a:C=bounded(C*(1-x/V0));trace.append(C)
    return tuple(trace),C,V0*C,V0*(c-C)
MODELS=(model('successive aliquot withdrawals from homogeneous solution each replaced by solute free solvent',{'V0':scalar('fixed solution volume'),'c':scalar('initial solute concentration'),'a':vec('ordered aliquot withdrawal volumes')},'staged_batch_solution_dilution','Conserve solute fraction at each replacement using the same total volume.',calc,(('concentration after each replacement vector', 'vector', False), ('final concentration', 'number', False), ('final solute amount', 'number', False), ('total solute removed', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
