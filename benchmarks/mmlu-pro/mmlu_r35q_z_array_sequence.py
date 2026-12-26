# SPDX-License-Identifier: Apache-2.0
"""Compute length of longest prefix matching each suffix by Z algorithm."""
from mmlu_r35q_support import *
def calc(v):
    n=len(v);v=ints(v,0,100000);z=[0]*n;l=r=0
    for i in range(1,n):
        if i<r:z[i]=min(r-i,z[i-l])
        while z[i]+i<n and v[z[i]]==v[z[i]+i]:z[i]+=1
        if i+z[i]>r:l=i;r=i+z[i]
    return tuple(z),max(z),sum(z),sum(i+z[i]==n for i in range(1,n))
MODELS=(model('numeric symbol sequence prefix match z array with zero at first position',{'v':vec('symbol sequence vector')},'z_array_sequence','Compute length of longest prefix matching each suffix by Z algorithm.',calc,
(('z array', 'vector', False), ('maximum proper prefix match length', 'number', False), ('sum of proper prefix match lengths', 'number', False), ('nonempty proper border count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
