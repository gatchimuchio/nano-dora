# SPDX-License-Identifier: Apache-2.0
"""Construct Fenwick stored partial sums by low-bit ranges and evaluate prefix/range sums."""
from mmlu_r35q_support import *
def calc(v,l,r):
    n=len(v);l=integer(l,1,n);r=integer(r,l,n)
    a=tuple(sum(v[i-(i&-i):i]) for i in range(1,n+1))
    k=r;q=0;c=0
    while k:q+=a[k-1];k-=k&-k;c+=1
    return a,q,sum(v[l-1:r]),c,r&-r
MODELS=(model('one based fenwick tree over finite numeric array for prefix and range queries',{'v':vec('source value vector'),'l':scalar('range first index one based'),'r':scalar('range last index one based')},'fenwick_prefix_tree','Construct Fenwick stored partial sums by low-bit ranges and evaluate prefix/range sums.',calc,
(('fenwick internal array', 'vector', False), ('prefix sum at last index', 'number', False), ('inclusive range sum', 'number', False), ('number of fenwick nodes visited for prefix', 'number', False), ('size of last index fenwick stored block', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
