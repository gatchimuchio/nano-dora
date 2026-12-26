# SPDX-License-Identifier: Apache-2.0
"""Two-state mutation flows give exact recurrence and stationary allele fraction."""
from mmlu_r35q_support import *
def calc(a,b,p):
    probability(a,b,p)
    if a+b<=0 or a+b>=1:raise ValueError("nondegenerate monotone convergence")
    n=p*(1-a)+(1-p)*b;return b/(a+b),n,n-p,p*a,(1-p)*b
MODELS=(model('abstract neutral haploid population with reversible heritable two state mutation and no selection',{'a':rate('mutation probability from allele a to b per generation'),'b':rate('mutation probability from allele b to a per generation'),'p':rate('present allele a fraction')},'reversible_two_allele_mutation','Two-state mutation flows give exact recurrence and stationary allele fraction.',calc,
(('equilibrium allele a fraction', 'rate', False), ('next generation allele a fraction', 'rate', False), ('allele a fraction change per generation', 'number', False), ('current a to b mutation flow fraction', 'rate', False), ('current b to a mutation flow fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
