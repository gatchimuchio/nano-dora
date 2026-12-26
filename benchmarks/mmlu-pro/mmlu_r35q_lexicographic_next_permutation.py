# SPDX-License-Identifier: Apache-2.0
"""Find rightmost pivot and reverse suffix; compute inversion counts before and after."""
from mmlu_r35q_support import *
def calc(v):
    distinct(v);v=list(ints(v,0,10**7));n=len(v);positive(n)
    inv=lambda a:sum(a[i]>a[j] for i in range(n) for j in range(i+1,n))
    a=inv(v);i=n-2
    while i>=0 and v[i]>=v[i+1]:i-=1
    if i<0:w=v[::-1]
    else:
        j=n-1
        while v[j]<=v[i]:j-=1
        v[i],v[j]=v[j],v[i];w=v[:i+1]+v[i+1:][::-1]
    return tuple(w),i+1,a,inv(w)
MODELS=(model('next lexicographic permutation of a distinct integer vector with wraparound',{'v':vec('permutation value vector')},'lexicographic_next_permutation','Find rightmost pivot and reverse suffix; compute inversion counts before and after.',calc,
(('next permutation vector', 'vector', False), ('pivot one based index or zero on wrap', 'number', False), ('original inversion count', 'number', False), ('next inversion count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
