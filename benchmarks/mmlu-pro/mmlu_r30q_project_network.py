# SPDX-License-Identifier: Apache-2.0
"""Project-network scheduling, PERT and crashing economics."""
from mmlu_r30q_support import *

def pert_time(o,m,p):
    nonnegative(o,m,p)
    if not o<=m<=p:raise ValueError("inconsistent PERT times")
    return (o+4*m+p)/6

def pert_var(o,m,p):
    pert_time(o,m,p)
    return (p-o)**2/36

def critical_path(d,a,mode):
    n=len(d)
    if n>20 or len(a)!=n or any(len(r)!=n for r in a) or min(d)<0 or any(x not in (0,1) for r in a for x in r):raise ValueError("DAG expected")
    rest=set(range(n)); done={}; pred=[{j for j in range(n) if a[j][i]} for i in range(n)]
    while rest:
        ready=sorted(i for i in rest if pred[i]<=done.keys())
        if not ready:raise ValueError("cycle")
        for i in ready:
            done[i]=d[i]+max((done[j] for j in pred[i]),default=F(0));rest.remove(i)
    if mode=="duration":return max(done.values())
    return tuple(done[i]-d[i] for i in range(n))

def crash_slope(t,ct,c,cc):
    positive(t,ct);nonnegative(c,cc)
    if not ct<t or cc<c:raise ValueError("invalid crash bounds")
    return (cc-c)/(t-ct)

MODELS=(
 Model(r"pert activity|project evaluation and review technique activity",{"o":scalar("optimistic (?:time|duration)"),"m":scalar("most likely (?:time|duration)"),"p":scalar("pessimistic (?:time|duration)")},{
  r"expected (?:time|duration)":out("pert_expected","PERT beta approximation (optimistic+4*most likely+pessimistic)/6",pert_time),
  r"(?:time|duration) variance":out("pert_variance","PERT variance ((pessimistic-optimistic)/6)^2",pert_var)}),
 Model(r"project network with adjacency entry i,j meaning i precedes j",{"d":vec("activity durations"),"a":mat("adjacency matrix")},{
  r"(?:minimum )?project duration|critical path length":out("critical_path","topological earliest-finish recursion across prerequisite DAG",lambda d,a:critical_path(d,a,"duration")),
  r"earliest start times":out("critical_starts","topological earliest-start vector",lambda d,a:critical_path(d,a,"start"),kind="vector")}),
 Model(r"project activity crash model|crashing activity",{"t":scalar("normal (?:time|duration)"),"ct":scalar("crash (?:time|duration)"),"c":cash("normal cost"),"cc":cash("crash cost")},{
 r"(?:cost )?crash slope|crash cost per time unit":out("crash_slope","incremental crashing cost divided by time saved",crash_slope)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
