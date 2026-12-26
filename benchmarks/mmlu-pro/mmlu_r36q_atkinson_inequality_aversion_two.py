# SPDX-License-Identifier: Apache-2.0
"""Compute equivalent distributed income via harmonic mean and Atkinson relative inequality index."""
from mmlu_r36q_support import *
def calc(x):
    positive(*x);m=mean(x);e=1/mean(tuple(1/v for v in x))
    return m,e,1-e/m,m-e
MODELS=(model('positive finite equal weighted incomes with atkinson inequality aversion parameter two',{'x':vec('positive individual income vector')},'atkinson_inequality_aversion_two','Compute equivalent distributed income via harmonic mean and Atkinson relative inequality index.',calc,
(('average income', 'number', False), ('equally distributed equivalent income', 'number', False), ('atkinson inequality index', 'rate', False), ('mean minus equally distributed equivalent income', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
