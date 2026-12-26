# SPDX-License-Identifier: Apache-2.0
"""Apply Raoult and Dalton for equilibrium vapor mole composition over specified liquid."""
from mmlu_r37q_support import *
def calc(x,p):
    matching(x,p);total_prob(x);nonnegative(*p);q=tuple(a*b for a,b in zip(x,p));P=sum(q);positive(P)
    return q,P,tuple(t/P for t in q),sum(x[i] for i,u in enumerate(p) if u==0)
MODELS=(model('ideal liquid solution at fixed temperature with explicit liquid mole fractions and pure vapor pressures',{'x':vec('liquid mole fraction vector'),'p':vec('pure component saturation pressure vector')},'ideal_vapor_pressure_raoult_multicomponent','Apply Raoult and Dalton for equilibrium vapor mole composition over specified liquid.',calc,(('component equilibrium partial pressures vector', 'vector', False), ('total vapor pressure', 'number', False), ('vapor mole fraction vector', 'vector', False), ('nonvolatile liquid mole fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
