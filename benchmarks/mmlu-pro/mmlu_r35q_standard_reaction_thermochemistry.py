# SPDX-License-Identifier: Apache-2.0
"""Apply stoichiometric sums and constant-property Gibbs relationship at specified absolute temperature."""
from mmlu_r35q_support import *
def calc(n,h,s,T):
    matching(n,h,s);positive(T,*s)
    if not (min(n)<0<max(n)):raise ValueError("both reactants and products")
    H=dot(n,h);S=dot(n,s);G=H-T*S
    return H,S,G,'negative' if G<0 else 'positive' if G>0 else 'zero'
MODELS=(model('reaction standard state thermochemistry with species signed stoichiometries and constant standard enthalpies and entropies',{'n':vec('signed stoichiometric coefficients negative reactants positive products'),'h':vec('species standard formation enthalpies joules per mole'),'s':vec('species standard molar entropies joules per mole kelvin'),'T':scalar('absolute temperature kelvin')},'standard_reaction_thermochemistry','Apply stoichiometric sums and constant-property Gibbs relationship at specified absolute temperature.',calc,
(('standard reaction enthalpy joules per mole', 'number', False), ('standard reaction entropy joules per mole kelvin', 'number', False), ('standard reaction gibbs energy joules per mole', 'number', False), ('sign of standard reaction gibbs energy', 'label', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
