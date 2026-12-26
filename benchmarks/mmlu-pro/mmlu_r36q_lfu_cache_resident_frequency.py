# SPDX-License-Identifier: Apache-2.0
"""Simulate resident LFU with count reset on insertion and LRU tie resolution."""
from mmlu_r36q_support import *
def calc(x,c):
    x=ints(x,0,1000000);c=integer(c,1,100);cache={};hits=0
    for t,v in enumerate(x):
        if v in cache:cache[v]=(cache[v][0]+1,t);hits+=1
        else:
            if len(cache)==c:del cache[min(cache,key=lambda k:cache[k])]
            cache[v]=(1,t)
    keys=sorted(cache)
    return hits,len(x)-hits,tuple(keys),tuple(cache[k][0] for k in keys)
MODELS=(model('fully associative lfu cache starting empty with resident count reset and earliest recent use tie breaking',{'x':vec('reference identity vector'),'c':scalar('cache capacity')},'lfu_cache_resident_frequency','Simulate resident LFU with count reset on insertion and LRU tie resolution.',calc,
(('cache hit count', 'number', False), ('cache miss count', 'number', False), ('resident key vector ascending', 'vector', False), ('resident frequency vector in ascending key order', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
