# SPDX-License-Identifier: Apache-2.0
"""Recover integer log base two exactly from denominators instead of floating rounding."""
from mmlu_r37q_support import *
def calc(p):
    if not p:raise ValueError("empty probability vector")
    total_prob(p);hs=F(0);levels=[]
    for x in p:
        if not x:continue
        if x.numerator!=1 or x.denominator&(x.denominator-1):raise ValueError("dyadic inverse powers only")
        k=x.denominator.bit_length()-1;levels.append(k);hs+=x*k
    return hs,min(levels),max(levels),sum(x*x for x in p)
MODELS=(model('discrete entropy for normalized masses all integer powers of one half',{'p':vec('probability mass vector')},'entropy_exact_power_two','Recover integer log base two exactly from denominators instead of floating rounding.',calc,(('shannon entropy bits', 'number', False), ('minimum nonzero self information bits', 'number', False), ('maximum nonzero self information bits', 'number', False), ('collision probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
