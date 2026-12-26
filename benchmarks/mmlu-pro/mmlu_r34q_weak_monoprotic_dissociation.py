# SPDX-License-Identifier: Apache-2.0
"""Solve quadratic hydrogen concentration from mass conservation and equilibrium; no small-ionization approximation."""
from mmlu_r34q_support import *
def calc(C,K):
    positive(C,K);x=2*C*K/(sqrt(K*K+4*K*C)+K)
    if x<=0 or x>C:raise ValueError("concentration balance")
    return x,x/C,C-x,-math.log10(float(x))
MODELS=(model('ideal theoretical isolated monoprotic weak acid dissociation with solvent autoionization neglected',{'C':scalar('analytical acid molar concentration'),'K':scalar('acid dissociation constant')},'weak_monoprotic_dissociation','Solve quadratic hydrogen concentration from mass conservation and equilibrium; no small-ionization approximation.',calc,
(('equilibrium hydrogen molar concentration', 'number', True), ('acid dissociation fraction', 'rate', True), ('equilibrium undissociated acid molar concentration', 'number', True), ('ideal negative base ten hydrogen concentration log', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
