# SPDX-License-Identifier: Apache-2.0
"""Compute multiplicative order and modular inverse using coprime residue multiplication."""
from mmlu_r36q_support import *
def calc(a,m,k):
    m=integer(m,2,100000);a=integer(a,-100000,100000)%m;k=integer(k,0,10**7)
    if math.gcd(a,m)!=1:raise ValueError("unit residue required")
    x=a;r=1
    while x!=1:
        x=(x*a)%m;r+=1
    return r,pow(a,-1,m),pow(a,k,m),k%r
MODELS=(model('multiplicative order of a unit residue modulo a positive integer',{'a':scalar('base residue integer'),'m':scalar('modulus integer'),'k':scalar('nonnegative query exponent')},'multiplicative_modular_order','Compute multiplicative order and modular inverse using coprime residue multiplication.',calc,
(('multiplicative order', 'number', False), ('least nonnegative inverse residue', 'number', False), ('query modular power', 'number', False), ('query exponent reduced by order', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
