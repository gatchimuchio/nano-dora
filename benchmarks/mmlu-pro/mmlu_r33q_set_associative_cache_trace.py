# SPDX-License-Identifier: Apache-2.0
"""Set-associative cache LRU simulation on explicit block references."""
from mmlu_r33q_support import *
def calc(s,w,t):
    s,w=integer(s,1,64),integer(w,1,64);t=ints(t,0,10**9);sets=[[] for _ in range(s)];hits=misses=evict=0
    if not t or len(t)>1000:raise ValueError("reference budget")
    for b in t:
        q=sets[b%s]
        if b in q:hits+=1;q.remove(b)
        else:
            misses+=1
            if len(q)==w:q.pop(0);evict+=1
        q.append(b)
    return hits,misses,evict,F(hits,len(t)),tuple(x for q in sets for x in q)
MODELS=(model('initially empty read only set associative cache with modulo block indexing and least recently used eviction',{"s":scalar("number of cache sets"),"w":scalar("ways per set"),"t":vec("memory block reference sequence")},'set_associative_cache_trace','Set-associative cache LRU simulation on explicit block references.',calc,
(('number of cache hits', 'number', False), ('number of cache misses', 'number', False), ('number of occupied block evictions', 'number', False), ('cache hit ratio', 'number', False), ('final occupied blocks by ascending set and within set least to most recent', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
