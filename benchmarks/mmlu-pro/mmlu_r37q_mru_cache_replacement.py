# SPDX-License-Identifier: Apache-2.0
"""Track most recent accesses and evict MRU on misses when full."""
from mmlu_r37q_support import *
def calc(a,c):
    c=integer(c,1,1000);cache=[];hits=0;ev=[]
    for x in a:
        if x in cache:cache.remove(x);hits+=1
        elif len(cache)==c:ev.append(cache.pop())
        cache.append(x)
    return hits,len(a)-hits,tuple(cache),len(ev)
MODELS=(model('most recently used cache replacement with initially empty fully associative cache',{'a':vec('reference label sequence'),'c':scalar('cache capacity entries')},'mru_cache_replacement','Track most recent accesses and evict MRU on misses when full.',calc,(('hit count', 'number', False), ('miss count', 'number', False), ('final cache least to most recently used', 'vector', False), ('eviction count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
