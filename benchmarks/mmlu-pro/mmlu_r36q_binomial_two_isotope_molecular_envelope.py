# SPDX-License-Identifier: Apache-2.0
"""Derive isotope mass peak binomial probabilities and molecular mass shift moments."""
from mmlu_r36q_support import *
def calc(n,p,d,k):
    n=integer(n,1,200);k=integer(k,0,n);probability(p);positive(d)
    return n*p,n*p*d,n*p*(1-p)*d*d,F(math.comb(n,k))*p**k*(1-p)**(n-k),(1-p)**n
MODELS=(model('molecule with repeated identical element sites carrying independently distributed light and heavy isotopes only',{'n':scalar('number of identical element sites'),'p':rate('heavy isotope abundance'),'d':scalar('mass difference per heavy isotope'),'k':scalar('designated heavy isotope count')},'binomial_two_isotope_molecular_envelope','Derive isotope mass peak binomial probabilities and molecular mass shift moments.',calc,
(('mean heavy isotope count', 'number', False), ('mean molecular mass shift', 'number', False), ('variance of molecular mass shift', 'number', False), ('designated isotope count peak probability', 'rate', False), ('all light isotope peak probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
