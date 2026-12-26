# SPDX-License-Identifier: Apache-2.0
"""Compute Euler totient, number and sum of divisors and radical from bounded prime decomposition."""
from mmlu_r34q_support import *
def calc(n):
    n=integer(n,1,10**8);m=n;f=[]
    p=2
    while p*p<=m:
        k=0
        while m%p==0:k+=1;m//=p
        if k:f.append((p,k))
        p+=1
    if m>1:f.append((m,1))
    phi=math.prod(p**(k-1)*(p-1) for p,k in f)
    tau=math.prod(k+1 for p,k in f);sigma=math.prod((p**(k+1)-1)//(p-1) for p,k in f);rad=math.prod(p for p,k in f)
    return phi,tau,sigma,rad,len(f),sum(k for p,k in f)
MODELS=(model('positive integer prime factorization arithmetic with divisor functions',{'n':scalar('positive target integer')},'totient_divisors','Compute Euler totient, number and sum of divisors and radical from bounded prime decomposition.',calc,
(('euler totient', 'number', False), ('positive divisor count', 'number', False), ('sum of positive divisors', 'number', False), ('squarefree radical', 'number', False), ('number of distinct prime factors', 'number', False), ('prime factor count with multiplicity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
