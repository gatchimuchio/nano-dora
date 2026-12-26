# SPDX-License-Identifier: Apache-2.0
"""Derive Dalton partial pressures and mole fractions from independent gas contributions."""
from mmlu_r37q_support import *
def calc(n,T,V0,R):
    nonnegative(*n);positive(T,V0,R);nt=sum(n);positive(nt);p=tuple(x*R*T/V0 for x in n)
    return nt,tuple(x/nt for x in n),p,sum(p)
MODELS=(model('mixture of specified ideal nonreacting gases at common temperature and fixed volume',{'n':vec('mole amount vector'),'T':scalar('absolute temperature'),'V0':scalar('fixed volume'),'R':scalar('gas constant')},'ideal_gas_mixing_partial_pressure','Derive Dalton partial pressures and mole fractions from independent gas contributions.',calc,(('total moles', 'number', False), ('mole fraction vector', 'vector', False), ('partial pressure vector', 'vector', False), ('total pressure', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
