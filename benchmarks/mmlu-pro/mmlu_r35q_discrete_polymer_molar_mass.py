# SPDX-License-Identifier: Apache-2.0
"""Number-average and weight-average molar mass use chain number and mass weight respectively."""
from mmlu_r35q_support import *
def calc(N,M):
    matching(N,M);N=ints(N,1,1000000);positive(*M);n=sum(N);w=dot(N,M);mn=w/n;mw=sum(k*m*m for k,m in zip(N,M))/w
    return n,w,mn,mw,mw/mn
MODELS=(model('discrete polymer chain population with counts and species molar masses',{'N':vec('chain counts vector'),'M':vec('chain molar masses grams per mole')},'discrete_polymer_molar_mass','Number-average and weight-average molar mass use chain number and mass weight respectively.',calc,
(('total chain count', 'number', False), ('sum of chain molar masses weighted by chain count', 'number', False), ('number average molar mass grams per mole', 'number', False), ('weight average molar mass grams per mole', 'number', False), ('molar mass dispersity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
