# SPDX-License-Identifier: Apache-2.0
"""Evaluate item response probabilities, expected raw score, and additive Fisher information."""
from mmlu_r36q_support import *
def calc(d,t):
    def sig(x):
        z=float(x)
        if z>=0:return 1/(1+math.exp(-z))
        a=math.exp(z);return a/(1+a)
    p=tuple(sig(t-x) for x in d);v=tuple(x*(1-x) for x in p);I=sum(v);positive(I)
    return sum(p),I,1/math.sqrt(I),sum(v)
MODELS=(model('rasch dichotomous item test with local independence and unit logistic discrimination across explicit item difficulties',{'d':vec('ordered item difficulty vector'),'t':scalar('latent ability parameter')},'rasch_independent_test_information','Evaluate item response probabilities, expected raw score, and additive Fisher information.',calc,
(('expected total raw score', 'number', True), ('total test fisher information', 'number', True), ('asymptotic standard error of ability estimate', 'number', True), ('conditional raw score variance', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
