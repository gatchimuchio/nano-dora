# SPDX-License-Identifier: Apache-2.0
"""Open addressing simulation and effective memory-access models."""
from mmlu_r30q_support import *

def hash_stats(m,keys,j,kind):
    m=integer(m,1,500);j=integer(j,0,m-1)
    keys=tuple(integer(k,0,10**9) for k in keys)
    if len(keys)>m or len(keys)!=len(set(keys)):raise ValueError("distinct keys fitting hash table")
    table={};probes=0
    for k in keys:
        ptr=k%m;probes+=1
        while ptr in table:
            ptr=(ptr+1)%m;probes+=1
        table[ptr]=k
    if kind=="probe":return probes
    if j not in table:raise ValueError("empty slot")
    return table[j]

def tlb(h,t,m):
    probability(h);nonnegative(t,m)
    return t+m+(1-h)*m

def cache(c1,c2,p1,p2,m):
    probability(p1,p2);nonnegative(c1,c2,m)
    return c1+p1*(c2+p2*m)

MODELS=(
 Model(r"initially empty hash table using h\(k\)=k mod m with linear probing and wraparound",{"m":scalar("table size|m"),"keys":vec("insertion sequence|keys to insert"),"j":scalar("queried slot index|target slot index")},{
 r"key in queried slot|key at target slot":out("hash_linear_probe_slot","simulate open addressing in insertion order with modular wraparound",lambda **v:hash_stats(**v,kind="slot")),
 r"total probes including first probe per insertion":out("hash_linear_probe_cost","count each attempted slot during complete insertion simulation",lambda **v:hash_stats(**v,kind="probe"))}),
 Model(r"single-level page table and sequential tlb lookup without page faults",{"h":rate("tlb hit probability|tlb hit rate"),"t":unit("tlb lookup time","ns","nanoseconds"),"m":unit("memory access time","ns","nanoseconds")},{
 r"effective memory access time(?: in nanoseconds)?":out("tlb_access_time","TLB lookup plus one memory access on hit and two on miss",tlb,units=("ns","nanoseconds"))}),
 Model(r"serial two-level cache hierarchy with local miss probabilities",{"c1":unit("l1 access time","ns","nanoseconds"),"c2":unit("l2 access time","ns","nanoseconds"),"p1":rate("l1 local miss probability|l1 miss probability"),"p2":rate("l2 local miss probability|l2 miss probability"),"m":unit("additional main memory latency","ns","nanoseconds")},{
 r"average memory access time(?: in nanoseconds)?":out("two_level_cache_amat","L1 time plus L1 miss probability times (L2 time plus L2 local miss probability times memory penalty)",cache,units=("ns","nanoseconds"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
