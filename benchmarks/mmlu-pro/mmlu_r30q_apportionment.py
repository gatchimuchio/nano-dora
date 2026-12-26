# SPDX-License-Identifier: Apache-2.0
"""Seat allocation under explicit apportionment rules, with boundary ties rejected."""
from mmlu_r30q_support import *
def apportion(v,n,method):
    n=integer(n,1,2000);v=tuple(integer(x,0,10**12) for x in v)
    if not v or sum(v)<=0 or len(v)>64:raise ValueError("valid electorate")
    if method=="hamilton":
        q=[F(n*x,sum(v)) for x in v];a=[int(x) for x in q]
        while sum(a)<n:
            r=[x-y for x,y in zip(q,a)];w=[i for i,x in enumerate(r) if x==max(r)]
            if len(w)>n-sum(a):raise ValueError("ambiguous last seat")
            for i in w:a[i]+=1
        return tuple(a)
    a=[0]*len(v);assigned=0
    while assigned<n:
        scores=[F(x,s+1 if method=="dhondt" else 2*s+1) for x,s in zip(v,a)]
        peak=max(scores);w=[i for i,s in enumerate(scores) if s==peak]
        if assigned+len(w)>n:raise ValueError("ambiguous last seat")
        for i in w:a[i]+=1;assigned+=1
    return tuple(a)
MODELS=tuple(Model(ctx,{"v":vec("party vote counts|party vote totals"),"n":scalar("available seats|total seats")},{
 r"seat allocation(?: in party order)?":out("apportionment_"+m,"apply declared apportionment rule and reject unresolved boundary tie",lambda m=m,**v:apportion(**v,method=m),kind="vector")
}) for ctx,m in ((r"hamilton largest remainder apportionment","hamilton"),(r"d'hondt highest averages apportionment|jefferson seat apportionment","dhondt"),(r"sainte-lague highest averages apportionment","saintelague")))
def infer(question,choices):return infer_models(question,choices,MODELS)
