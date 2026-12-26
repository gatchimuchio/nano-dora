# SPDX-License-Identifier: Apache-2.0
"""Compute population-weighted capacity and per-state contributions without mechanistic assumptions."""
from mmlu_r37q_support import *
def calc(p,k,E):
    matching(p,k);total_prob(p);nonnegative(*k,E);r0=tuple(E*a*b for a,b in zip(p,k));total=sum(r0)
    return dot(p,k),r0,total,sum(a for a,b in zip(p,k) if not b)
MODELS=(model('abstract enzyme population with independently specified reversible state fractions and catalytic capacities',{'p':vec('fractional state population vector'),'k':vec('per state catalytic capacity vector'),'E':scalar('total enzyme amount')},'conditional_enzyme_active_fraction','Compute population-weighted capacity and per-state contributions without mechanistic assumptions.',calc,(('population weighted catalytic capacity', 'number', False), ('state rate contribution vector', 'vector', False), ('overall abstract turnover rate', 'number', False), ('inactive enzyme fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
