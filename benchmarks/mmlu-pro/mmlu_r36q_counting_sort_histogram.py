# SPDX-License-Identifier: Apache-2.0
"""Compute histogram, cumulative counts and sorted sequence from declared key range."""
from mmlu_r36q_support import *
def calc(x,k):
    k=integer(k,0,100);x=ints(x,0,k);a=[0]*(k+1)
    for i in x:a[i]+=1
    c=[];z=0
    for i in a:z+=i;c.append(z)
    return tuple(a),tuple(c),tuple(i for i,n in enumerate(a) for _ in range(n))
MODELS=(model('stable cumulative counting sort of bounded nonnegative integer keys',{'x':vec('input integer key sequence'),'k':scalar('maximum allowed key')},'counting_sort_histogram','Compute histogram, cumulative counts and sorted sequence from declared key range.',calc,
(('key count vector', 'vector', False), ('inclusive cumulative count vector', 'vector', False), ('sorted key vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
