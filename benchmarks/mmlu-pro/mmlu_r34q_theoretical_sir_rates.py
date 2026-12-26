# SPDX-License-Identifier: Apache-2.0
"""Mass-conserving theoretical SIR instantaneous rates and model reproductive ratios."""
from mmlu_r34q_support import *
def calc(s,i,r,b,g):
    total_prob((s,i,r));positive(b,g);u=b*s*i;v=g*i
    return -u,u-v,v,b/g,b*s/g
MODELS=(model('abstract normalized deterministic sir compartment model with homogeneous mixing and constant coefficients',{'s':rate('susceptible compartment fraction'),'i':rate('infectious compartment fraction'),'r':rate('removed compartment fraction'),'b':scalar('dimensionless model transmission rate coefficient'),'g':scalar('dimensionless model removal rate coefficient')},'theoretical_sir_rates','Mass-conserving theoretical SIR instantaneous rates and model reproductive ratios.',calc,
(('instantaneous susceptible fraction change rate', 'number', False), ('instantaneous infectious fraction change rate', 'number', False), ('instantaneous removed fraction change rate', 'number', False), ('basic model reproduction ratio', 'number', False), ('effective model reproduction ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
