# SPDX-License-Identifier: Apache-2.0
"""Enumerate partitions by original observation indices and count two-sided tail with ties."""
from mmlu_r35q_support import *
def calc(a,b):
    n=len(a);m=len(b);positive(n,m);z=tuple(a)+tuple(b)
    if n+m>15:raise ValueError("enumeration budget")
    t=mean(a)-mean(b);S=sum(z);w=math.comb(n+m,n);h=g=0
    for idx in combinations(range(n+m),n):
        u=sum(z[i] for i in idx);d=u/n-(S-u)/m
        h+=abs(d)>=abs(t);g+=d<=t
    return t,w,h,F(h,w),F(g,w)
MODELS=(model('exact two independent group permutation test of mean difference conditional on fixed pooled data',{'a':vec('first sample vector'),'b':vec('second sample vector')},'equal_size_permutation','Enumerate partitions by original observation indices and count two-sided tail with ties.',calc,
(('observed signed mean difference', 'number', False), ('distinct index assignment count', 'number', False), ('two sided tail assignment count', 'number', False), ('exact two sided permutation probability', 'rate', False), ('exact lower tail permutation probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
