# SPDX-License-Identifier: Apache-2.0
"""Closed acyclic precedence plans and explicit half-open interval schedules."""
from collections import deque
from fractions import Fraction
from itertools import combinations
import re
from mmlu_r45_ops_common import answer, distinct_names, number, safe_infer, symbol
V=r"([a-z][a-z0-9_]{0,23})"
F=Fraction

class Plan:
    def __init__(self,dur,p):
        self.d=dur;self.v=set(dur);self.p=p
        self.s={x:set() for x in self.v}
        for x in self.v:
            if not self.p[x]<=self.v or x in self.p[x]:raise ValueError("invalid prerequisite")
            for a in self.p[x]:self.s[a].add(x)
        deg={x:len(self.p[x]) for x in self.v};q=deque(sorted(x for x in self.v if not deg[x]));order=[]
        while q:
            x=q.popleft();order.append(x)
            for y in sorted(self.s[x]):
                deg[y]-=1
                if not deg[y]:q.append(y)
        if len(order)!=len(self.v):raise ValueError("precedence cycle")
        self.order=order;self.es={};self.ef={}
        for x in order:
            self.es[x]=max((self.ef[a] for a in self.p[x]),default=F(0));self.ef[x]=self.es[x]+self.d[x]
        self.T=max(self.ef.values());self.ls={};self.lf={}
        for x in reversed(order):
            self.lf[x]=min((self.ls[y] for y in self.s[x]),default=self.T);self.ls[x]=self.lf[x]-self.d[x]
        self.total_float={x:self.ls[x]-self.es[x] for x in self.v}
        self.free_float={x:min((self.es[y] for y in self.s[x]),default=self.T)-self.ef[x] for x in self.v}
        self.trace=f"complete precedence plan; durations={sorted(dur.items())}; predecessors={[(k,sorted(v)) for k,v in sorted(p.items())]}; origin=0; unlimited parallel resources"
    def predecessors(self,x):
        seen=set();q=list(self.p[x])
        while q:
            a=q.pop()
            if a in seen:continue
            seen.add(a);q.extend(self.p[a])
        return seen
    def successors(self,x):
        seen=set();q=list(self.s[x])
        while q:
            a=q.pop()
            if a in seen:continue
            seen.add(a);q.extend(self.s[a])
        return seen
    def critical_paths(self):
        cnt={}
        for x in self.order:
            cnt[x]=1 if not self.p[x] and self.total_float[x]==0 else sum(cnt[a] for a in self.p[x] if self.total_float[x]==0 and self.ef[a]==self.es[x] and self.total_float[a]==0)
        return sum(cnt[x] for x in self.v if not self.s[x] and self.ef[x]==self.T)
    def topological_count(self):
        if len(self.v)>15:raise ValueError("schedule enumeration bound")
        vs=sorted(self.v);ix={x:i for i,x in enumerate(vs)}
        req=[sum(1<<ix[a] for a in self.p[x]) for x in vs];dp={0:1};full=(1<<len(vs))-1
        for mask in range(full):
            if mask not in dp:continue
            for i,p in enumerate(req):
                bit=1<<i
                if not mask&bit and mask&p==p:dp[mask|bit]=dp.get(mask|bit,0)+dp[mask]
        return dp.get(full,0)

def plan(parts):
    if parts[0] not in ("the project has the following complete activities","the project activities are completely specified","the following is a complete precedence plan with unlimited parallel resources"):return None
    dur={};p={}
    for line in parts[1:]:
        if not (m:=re.fullmatch(r"activity "+V+r" takes (.+?) and (?:requires|depends on) (.+)",line)):return None
        x,n,s=m.groups();v=number(n)
        if x in dur or v<=0:return None
        dur[x]=v;p[x]=set(distinct_names(s,empty=True))
    if not 1<=len(dur)<=40:return None
    return Plan(dur,p)

def solve_plan(parts,q):
    p=plan(parts)
    if p is None:return None
    def ret(rule,v,kind="number"):return answer("plan_"+rule,v,kind,p.trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |find the |give the )","",q)
    common={"minimum project duration":lambda:p.T,"project completion time":lambda:p.T,
       "total activity duration":lambda:sum(p.d.values()),"number of activities":lambda:len(p.v),
       "number of critical activities":lambda:sum(not x for x in p.total_float.values()),
       "number of critical paths":p.critical_paths,"number of valid activity orderings":p.topological_count,
       "number of starting activities":lambda:sum(not x for x in p.p.values()),
       "number of finishing activities":lambda:sum(not x for x in p.s.values()),
       "maximum total float":lambda:max(p.total_float.values()),
       "maximum free float":lambda:max(p.free_float.values())}
    if query in common:return ret(query.replace(" ","_"),common[query]())
    sets={"critical activities":lambda:frozenset(x for x in p.v if not p.total_float[x]),
          "starting activities":lambda:frozenset(x for x in p.v if not p.p[x]),
          "finishing activities":lambda:frozenset(x for x in p.v if not p.s[x]),
          "noncritical activities":lambda:frozenset(x for x in p.v if p.total_float[x]>0)}
    if query in sets:return ret(query.replace(" ","_"),sets[query](),"set")
    if z:=re.fullmatch(r"(earliest start|earliest finish|latest start|latest finish|total float|free float|number of direct prerequisites|number of all prerequisites|number of immediate successors|number of all successors) of (?:activity )?"+V,query):
        op,x=z.groups();d={"earliest start":lambda:p.es[x],"earliest finish":lambda:p.ef[x],"latest start":lambda:p.ls[x],
        "latest finish":lambda:p.lf[x],"total float":lambda:p.total_float[x],"free float":lambda:p.free_float[x],
        "number of direct prerequisites":lambda:len(p.p[x]),"number of all prerequisites":lambda:len(p.predecessors(x)),
        "number of immediate successors":lambda:len(p.s[x]),"number of all successors":lambda:len(p.successors(x))}
        return ret(op.replace(" ","_"),d[op]())
    if z:=re.fullmatch(r"(direct prerequisites|all prerequisites|immediate successors|all successors) of (?:activity )?"+V,query):
        op,x=z.groups();d={"direct prerequisites":lambda:p.p[x],"all prerequisites":lambda:p.predecessors(x),
             "immediate successors":lambda:p.s[x],"all successors":lambda:p.successors(x)}
        return ret(op.replace(" ","_"),frozenset(d[op]()),"set")
    if z:=re.fullmatch(r"is activity "+V+" critical",q):return ret("critical_membership",p.total_float[z[1]]==0,"bool")
    if z:=re.fullmatch(r"must activity "+V+" precede activity "+V,q):
        return ret("precedence",z[1] in p.predecessors(z[2]),"bool")
    if z:=re.fullmatch(r"can activity "+V+" and activity "+V+" be executed concurrently without violating precedence",q):
        a,b=z.groups()
        if a not in p.v or b not in p.v or a==b:return None
        return ret("precedence_independence",a not in p.predecessors(b) and b not in p.predecessors(a),"bool")
    if z:=re.fullmatch(r"activities available after completing (.+)",query):
        S=set(distinct_names(z[1],empty=True))
        if not S<=p.v or any(not p.p[x]<=S for x in S):return None
        return ret("available_actions",frozenset(x for x in p.v-S if p.p[x]<=S),"set")
    return None

class Schedule:
    def __init__(self,intervals,horizon):
        self.a=intervals;self.h=horizon
        if any(s>=e for s,e in self.a.values()):raise ValueError("nonpositive interval")
        if horizon is not None and (horizon[0]>=horizon[1] or any(not horizon[0]<=s<e<=horizon[1] for s,e in intervals.values())):raise ValueError("invalid horizon")
        self.times=sorted({x for s in self.a.values() for x in s}|(set(horizon) if horizon else set()))
        self.segments=tuple((a,b,frozenset(x for x,(s,e) in self.a.items() if s<=a<e)) for a,b in zip(self.times,self.times[1:]))
        self.trace=f"complete half-open schedule={sorted(intervals.items())}; horizon={horizon}"
    def horizon(self):
        if self.h is None:raise ValueError("explicit horizon required")
        return self.h[1]-self.h[0]
    def concurrent(self,t):return frozenset(x for x,(s,e) in self.a.items() if s<=t<e)
    def overlap(self,a,b):
        s,e=self.a[a];t,f=self.a[b];return max(F(0),min(e,f)-max(s,t))

def schedule(parts):
    if parts[0] not in ("the complete schedule uses half-open intervals","the following complete schedule uses half-open intervals","the following are complete half-open activity intervals"):return None
    a={};h=None
    for s in parts[1:]:
        if z:=re.fullmatch(r"activity "+V+r" runs from (.+) to (.+)",s):
            k,x,y=z.groups()
            if k in a:return None
            a[k]=(number(x),number(y))
        elif z:=re.fullmatch(r"(?:the )?horizon is from (.+) to (.+)",s):
            if h is not None:return None
            h=(number(z[1]),number(z[2]))
        else:return None
    if not 1<=len(a)<=60:return None
    return Schedule(a,h)

def solve_schedule(parts,q):
    p=schedule(parts)
    if p is None:return None
    def ret(rule,v,kind="number"):return answer("interval_"+rule,v,kind,p.trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |find the )","",q)
    pairs=list(combinations(p.a,2))
    busy=lambda:sum((b-a for a,b,S in p.segments if S),F(0))
    checks={"number of intervals":lambda:len(p.a),"total duration of all activities":lambda:sum(e-s for s,e in p.a.values()),
      "elapsed span":lambda:max(e for s,e in p.a.values())-min(s for s,e in p.a.values()),
      "total busy time":busy,"total idle time":lambda:p.horizon()-busy(),
      "peak concurrent activity count":lambda:max(len(S) for a,b,S in p.segments),
      "number of overlapping activity pairs":lambda:sum(p.overlap(x,y)>0 for x,y in pairs),
      "number of nonoverlapping activity pairs":lambda:sum(not p.overlap(x,y) for x,y in pairs),
      "time with at least two active activities":lambda:sum((b-a for a,b,S in p.segments if len(S)>=2),F(0)),
      "time with exactly one active activity":lambda:sum((b-a for a,b,S in p.segments if len(S)==1),F(0)),
      "busy fraction of the horizon":lambda:busy()/p.horizon(),
      "activity time averaged concurrency over the horizon":lambda:sum(e-s for s,e in p.a.values())/p.horizon()}
    if query in checks:return ret(query.replace(" ","_"),checks[query]())
    if z:=re.fullmatch(r"duration of activity "+V,query):
        s,e=p.a[z[1]];return ret("duration",e-s)
    if z:=re.fullmatch(r"overlap duration of activities "+V+" and "+V,query):
        return ret("overlap_duration",p.overlap(z[1],z[2]))
    if z:=re.fullmatch(r"gap between activities "+V+" and "+V,query):
        a,b=(p.a[x] for x in z.groups());return ret("gap",max(F(0),max(a[0],b[0])-min(a[1],b[1])))
    if z:=re.fullmatch(r"(?:do activities|does activity) "+V+r" (?:and|overlap with) (?:activity )?"+V+r"(?: overlap)?",q):
        if z[1]==z[2]:return None
        return ret("overlap",p.overlap(z[1],z[2])>0,"bool")
    if z:=re.fullmatch(r"does activity "+V+" finish before or at the start of activity "+V,q):
        return ret("ordered_intervals",p.a[z[1]][1]<=p.a[z[2]][0],"bool")
    if z:=re.fullmatch(r"(number of active activities|active activities) at time (.+)",query):
        op,t=z.groups();S=p.concurrent(number(t))
        return ret("active_count" if op.startswith("number") else "active_set",len(S) if op.startswith("number") else S,"number" if op.startswith("number") else "set")
    if z:=re.fullmatch(r"(?:total )?time with (exactly|at least|at most) (\d{1,2}) active activities",query):
        op,k=z.groups();k=int(k);comp={"exactly":lambda n:n==k,"at least":lambda n:n>=k,"at most":lambda n:n<=k}[op]
        if comp(0):p.horizon()
        return ret("concurrency_"+op.replace(" ","_"),sum((b-a for a,b,S in p.segments if comp(len(S))),F(0)))
    return None

def solve(parts,q):
    return solve_plan(parts,q) if parts[0].startswith(("the project","the following is a complete precedence")) else solve_schedule(parts,q)
def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
