# SPDX-License-Identifier: Apache-2.0
"""Nonwashout equilibrium sets growth rate equal to dilution and mass balance gives substrate and biomass concentrations."""
from mmlu_r35q_support import *
def calc(m,K,V,Q,S,Y):
    positive(m,K,V,Q,S,Y);D=Q/V
    if Y>1 or D>=m*S/(K+S):raise ValueError("nonwashout and mass yield at most one")
    s=K*D/(m-D);x=Y*(S-s)
    return D,s,x,x*Q,(S-s)*Q
MODELS=(model('ideal steady single substrate continuous culture obeying monod kinetics without decay',{'m':scalar('maximum specific growth rate per hour'),'K':scalar('monod half saturation concentration grams per litre'),'V':scalar('reactor liquid volume litres'),'Q':scalar('medium volume flow litres per hour'),'S':scalar('inlet growth substrate grams per litre'),'Y':scalar('constant biomass to substrate mass yield')},'monod_chemostat_steady','Nonwashout equilibrium sets growth rate equal to dilution and mass balance gives substrate and biomass concentrations.',calc,
(('dilution rate per hour', 'number', False), ('steady residual substrate grams per litre', 'number', False), ('steady biomass grams per litre', 'number', False), ('biomass outflow grams per hour', 'number', False), ('substrate consumed grams per hour', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
