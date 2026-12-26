# SPDX-License-Identifier: Apache-2.0
"""Insertion-only count-min sketch with fully observed hash bucket indices."""
from mmlu_r33q_support import *
def calc(h,w,v,k):
    scalar_grid(h);matching(h,v);w=integer(w,1,100);k=integer(k,1,len(v))-1;v=ints(v,0,10**7)
    hh=tuple(ints(r,0,w-1) for r in h);c=[[0]*w for _ in h[0]]
    for inds,x in zip(hh,v):
        for j,i in enumerate(inds):c[j][i]+=x
    qs=tuple(c[j][i] for j,i in enumerate(hh[k]));estimate=min(qs)
    return tuple(tuple(r) for r in c),qs,estimate,estimate-v[k],sum(v)
MODELS=(model('initially zero insertion only count min sketch with rows of item hash index matrix corresponding to distinct items and columns to hash functions',{"h":mat("zero based hash index matrix"),"w":scalar("bucket count per hash function"),"v":vec("true item increment totals"),"k":scalar("queried one based item index")},'count_min_explicit_hash','Insertion-only count-min sketch with fully observed hash bucket indices.',calc,
(('final counter matrix by hash function', 'matrix', False), ('queried bucket counters', 'vector', False), ('estimated queried frequency', 'number', False), ('overestimation of queried frequency', 'number', False), ('sum of counters within each hash function', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
