# SPDX-License-Identifier: Apache-2.0
"""Reachability and exact partition-refinement minimization of small deterministic automata."""
from mmlu_r32q_support import *
def minimize(T,Fv,start):
    scalar_grid(T);n=len(T);T=tuple(tuple(integer(x,1,n)-1 for x in r) for r in T)
    finals=set(integer(x,1,n)-1 for x in Fv);start=integer(start,1,n)-1
    seen={start};pending=[start]
    while pending:
        for x in T[pending.pop()]:
            if x not in seen:seen.add(x);pending.append(x)
    group={x:int(x in finals) for x in seen}
    while True:
        sig={x:(group[x],tuple(group[z] for z in T[x])) for x in seen}
        classes={v:i for i,v in enumerate(sorted(set(sig.values())))}
        new={x:classes[v] for x,v in sig.items()}
        if len(set(new.values()))==len(set(group.values())):
            group=new;break
        group=new
    return len(seen),n-len(seen),len(set(group.values())),len(set(group[x] for x in seen if x in finals)),len(set(group[x] for x in seen if x not in finals))
MODELS=(model(r"complete deterministic finite automaton over ordered alphabet with one-based states for reachable minimization",{"T":mat("transition table"),"Fv":vec("accepting state list"),"start":scalar("initial state")},"dfa_minimal_states","Remove unreachable states then refine accepting/rejecting partitions by transition signatures.",minimize,(
("number of reachable states","number",False),("number of unreachable states","number",False),("minimum number of equivalent reachable dfa states","number",False),("number of accepting equivalence classes","number",False),("number of rejecting equivalence classes","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
