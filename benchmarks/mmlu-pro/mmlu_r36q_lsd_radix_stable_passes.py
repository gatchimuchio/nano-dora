# SPDX-License-Identifier: Apache-2.0
"""Perform bounded digit passes in base and retain intermediate sequence."""
from mmlu_r36q_support import *
def calc(x,b,p):
    x=ints(x,0,10**7);b=integer(b,2,36);p=integer(p,1,12);k=1
    for _ in range(p):x=tuple(sorted(x,key=lambda u:u//k%b));k*=b
    return x,k,max(x)//k,tuple(v//(k//b)%b for v in x)
MODELS=(model('least significant digit stable radix sorting of nonnegative integer keys in explicit base',{'x':vec('input integer key sequence'),'b':scalar('radix integer'),'p':scalar('number of completed stable passes')},'lsd_radix_stable_passes','Perform bounded digit passes in base and retain intermediate sequence.',calc,
(('sequence after specified passes', 'vector', False), ('place value for next digit', 'number', False), ('maximum key quotient after processed digits', 'number', False), ('last pass digit vector in output order', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
