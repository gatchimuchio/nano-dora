# SPDX-License-Identifier: Apache-2.0
"""Conserve thermal energy to find common equilibrium and signed body heat changes."""
from mmlu_r37q_support import *
def calc(C,T):
    matching(C,T);positive(*C,*T);eq=dot(C,T)/sum(C);q=tuple(c*(eq-t) for c,t in zip(C,T))
    return eq,q,sum(q),sum(x for x in q if x>0)
MODELS=(model('isolated thermal contact of solids with constant positive heat capacities and no phase change',{'C':vec('body total heat capacities vector'),'T':vec('initial absolute temperatures vector')},'solid_mixing_adiabatic_equilibrium','Conserve thermal energy to find common equilibrium and signed body heat changes.',calc,(('final common absolute temperature', 'number', False), ('body signed heat gained vector', 'vector', False), ('net heat gained by all bodies', 'number', False), ('total transferred heat magnitude', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
