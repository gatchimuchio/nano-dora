# SPDX-License-Identifier: Apache-2.0
"""Bucket occupancy and successful chain scan cost from integer key modulo table size."""
from mmlu_r35q_support import *
def calc(m,v,k):
    m=integer(m,1,10000);v=ints(v,0,10**9);distinct(v);k=integer(k,0,10**9)
    if k not in v:raise ValueError("existing lookup")
    a=[[] for _ in range(m)]
    for x in v:a[x%m].append(x)
    w=tuple(len(b) for b in a)
    return w,max(w),sum(x>0 for x in w),F(len(v),m),a[k%m].index(k)+1
MODELS=(model('empty separate chaining hash table with modulo key buckets and append insertion order',{'m':scalar('bucket count'),'v':vec('distinct insertion key vector'),'k':scalar('existing key for lookup')},'separate_chaining_hash','Bucket occupancy and successful chain scan cost from integer key modulo table size.',calc,
(('bucket chain length vector', 'vector', False), ('longest chain length', 'number', False), ('nonempty bucket count', 'number', False), ('load factor', 'number', False), ('successful comparisons for specified key', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
