# SPDX-License-Identifier: Apache-2.0
"""Difference-array accumulation evaluates all inclusive indexed range additions without overwriting overlapping updates."""
from mmlu_r34q_support import *
def calc(v,A,k):
    n=len(v);k=integer(k,1,n);scalar_grid(A)
    if len(A[0])!=3:raise ValueError("range update format")
    d=[F(0)]*(n+1)
    for l,r,x in A:
        l=integer(l,1,n);r=integer(r,l,n)
        d[l-1]+=x;d[r]-=x
    s=F(0);result=[]
    for x,z in zip(v,d):
        s+=z;result.append(x+s)
    return tuple(result),result[k-1],sum(result),max(result),min(result)
MODELS=(model('numeric array with inclusive one based additive interval updates',{'v':vec('initial value vector'),'A':mat('start end increment rows'),'k':scalar('queried position')},'range_update_differences','Difference-array accumulation evaluates all inclusive indexed range additions without overwriting overlapping updates.',calc,
(('final array values', 'vector', False), ('queried final value', 'number', False), ('sum of final array', 'number', False), ('largest final array value', 'number', False), ('smallest final array value', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
