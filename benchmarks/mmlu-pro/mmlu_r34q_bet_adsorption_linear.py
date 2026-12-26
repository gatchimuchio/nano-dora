# SPDX-License-Identifier: Apache-2.0
"""BET coverage and loading from relative pressure; linear plot ordinate, intercept and slope."""
from mmlu_r34q_support import *
def calc(q,C,x):
    positive(q,C)
    if not 0<x<1:raise ValueError("interior relative pressure required")
    y=q*C*x/((1-x)*(1+(C-1)*x))
    return y,y/q,x/(y*(1-x)),1/(q*C),(C-1)/(q*C)
MODELS=(model('ideal bet multilayer adsorption isotherm at specified relative pressure',{'q':scalar('monolayer loading capacity'),'C':scalar('bet affinity constant'),'x':rate('relative pressure')},'bet_adsorption_linear','BET coverage and loading from relative pressure; linear plot ordinate, intercept and slope.',calc,
(('equilibrium multilayer loading', 'number', False), ('loading relative to monolayer capacity', 'number', False), ('bet linear plot ordinate', 'number', False), ('bet linear plot intercept', 'number', False), ('bet linear plot slope', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
