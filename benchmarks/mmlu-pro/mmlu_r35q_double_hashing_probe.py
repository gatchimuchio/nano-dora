# SPDX-License-Identifier: Apache-2.0
"""Deterministic probe path with two hashes and strict empty slot requirement."""
from mmlu_r35q_support import *
def calc(m,v,k):
    m=integer(m,2,101);v=ints(v,0,10**8);k=integer(k,0,10**8);distinct(v)
    if any(m%d==0 for d in range(2,math.isqrt(m)+1)) or len(v)>=m or k in v:raise ValueError("prime and free slot")
    a=[-1]*m;probes=[];indices=[]
    for x in (*v,k):
        for j in range(m):
            i=(x%m+j*(1+x%(m-1)))%m
            if a[i]<0:break
        else:raise ValueError("unexpected full")
        probes.append(j+1);indices.append(i)
        if x!=k:a[i]=x
    return tuple(a),sum(probes[:-1]),probes[-1],indices[-1],F(len(v),m)
MODELS=(model('empty open addressing table double hashing with prime size and secondary step one plus key modulo size minus one',{'m':scalar('prime table size'),'v':vec('distinct inserted key vector'),'k':scalar('fresh next insertion key')},'double_hashing_probe','Deterministic probe path with two hashes and strict empty slot requirement.',calc,
(('table after observed keys minus one empty', 'vector', False), ('total observed key probes', 'number', False), ('fresh key insertion probe count', 'number', False), ('fresh key insertion slot zero based', 'number', False), ('observed load factor', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
