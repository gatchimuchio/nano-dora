# SPDX-License-Identifier: Apache-2.0
"""Exact finite optimization, vertex geometry, dynamic programs and networks."""
from fractions import Fraction as F
from itertools import combinations
from collections import deque
import re

from mmlu_model_support import ASK, NUM, SEQ, clean, field, field_vector, number, seq, result, vector_result
from mmlu_algebra import _poly


def vertices(constraints):
    """All feasible vertices of closed 2D halfspaces a*x+b*y <= c."""
    if not 2<=len(constraints)<=64:raise ValueError("invalid LP size")
    out=set()
    for (a,b,c),(d,e,f) in combinations(constraints,2):
        det=a*e-b*d
        if not det:continue
        x,y=(c*e-b*f)/det,(a*f-c*d)/det
        if all(r*x+s*y<=t for r,s,t in constraints):out.add((x,y))
    return tuple(sorted(out))


def lp2(objective, constraints, maximize=True):
    """Explicit vertices and recession rays; reject unbounded or no-vertex polyhedra."""
    objective=tuple(map(F,objective))
    constraints=tuple(tuple(map(F,r)) for r in constraints)
    if len(objective)!=2 or any(len(r)!=3 for r in constraints):raise ValueError("invalid LP")
    points=vertices(constraints)
    if not points:raise ValueError("no feasible vertex")
    # A nonzero improving feasible direction exists iff intersecting the
    # homogeneous recession cone with [-1,1]^2 admits an improving vertex.
    cone=tuple((a,b,F(0)) for a,b,c in constraints)+((F(1),F(0),F(1)),(-F(1),F(0),F(1)),(F(0),F(1),F(1)),(F(0),-F(1),F(1)))
    score=lambda p: objective[0]*p[0]+objective[1]*p[1]
    direction=[score(p) for p in vertices(cone)]
    if (maximize and max(direction)>0) or (not maximize and min(direction)<0):
        raise ValueError("unbounded objective")
    scores=[score(p) for p in points]; optimum=(max if maximize else min)(scores)
    return optimum,tuple(p for p in points if score(p)==optimum),points


def bounded_integer_lp(objective,constraints,lower,upper,maximize=True):
    if len(lower)!=2 or len(upper)!=2 or any(int(x)!=x for x in (*lower,*upper)) or any(x>y for x,y in zip(lower,upper)):
        raise ValueError("invalid integer box")
    if (upper[0]-lower[0]+1)*(upper[1]-lower[1]+1)>250000:raise ValueError("box too large")
    feasible=[(x,y) for x in range(int(lower[0]),int(upper[0])+1) for y in range(int(lower[1]),int(upper[1])+1)
              if all(a*x+b*y<=c for a,b,c in constraints)]
    if not feasible:raise ValueError("infeasible")
    key=lambda p:objective[0]*p[0]+objective[1]*p[1]
    value=(max if maximize else min)(map(key,feasible))
    return value,tuple(p for p in feasible if key(p)==value)


def knapsack(weights,values,capacity,fractional=False):
    if not 1<=len(weights)==len(values)<=200 or min(weights)<=0 or min(values)<0 or capacity<0:
        raise ValueError("invalid knapsack")
    if fractional:
        rem=capacity;value=F(0);taken=[]
        for i in sorted(range(len(weights)),key=lambda i:values[i]/weights[i],reverse=True):
            take=min(rem,weights[i]);value+=take*values[i]/weights[i];rem-=take
            taken.append((i,take/weights[i]))
            if rem==0:break
        return value,tuple(taken)
    if capacity.denominator!=1 or capacity>100000 or any(w.denominator!=1 for w in weights) or len(weights)*capacity>2_000_000:
        raise ValueError("bounded integer capacities required")
    cap=int(capacity);dp=[F(0)]*(cap+1)
    for w,v in zip(weights,values):
        w=int(w)
        for c in range(cap,w-1,-1):dp[c]=max(dp[c],dp[c-w]+v)
    return dp[-1],None


def assignment(costs,maximize=False):
    """Minimum/maximum square one-to-one assignment using subset DP."""
    n=len(costs)
    if not 1<=n<=14 or any(len(r)!=n for r in costs):raise ValueError("invalid matrix size")
    dp={0:F(0)}
    for i,row in enumerate(costs):
        nxt={}
        for mask,value in dp.items():
            for j,c in enumerate(row):
                if mask>>j&1:continue
                m=mask|1<<j;v=value+c
                if m not in nxt or (v>nxt[m] if maximize else v<nxt[m]):nxt[m]=v
        dp=nxt
    return dp[(1<<n)-1]


def weighted_intervals(tasks):
    """Nonoverlapping half-open intervals; weighted value and unit-weight count."""
    if len(tasks)>250 or any(a>=b or w<0 for a,b,w in tasks):raise ValueError("invalid interval")
    tasks=sorted(tasks,key=lambda x:x[1]);dp=[F(0)]
    for i,(start,end,value) in enumerate(tasks):
        p=max((j+1 for j in range(i) if tasks[j][1]<=start),default=0)
        dp.append(max(dp[-1],value+dp[p]))
    return dp[-1]


def max_flow(edges,source,sink):
    """Edmonds-Karp with exact capacities and explicit directed arcs."""
    nodes={v for u,v,c in edges}|{u for u,v,c in edges}
    if source==sink or not {source,sink}<=nodes or len(nodes)>100 or len(edges)>1000 or any(c<0 or u==v for u,v,c in edges):
        raise ValueError("invalid network")
    residual={u:{} for u in nodes}
    for u,v,c in edges:
        residual[u][v]=residual[u].get(v,F(0))+c
        residual[v].setdefault(u,F(0))
    flow=F(0)
    while True:
        parent={source:None};queue=deque([source])
        while queue and sink not in parent:
            u=queue.popleft()
            for v,c in sorted(residual[u].items()):
                if c>0 and v not in parent:parent[v]=u;queue.append(v)
        if sink not in parent:break
        chain=[];v=sink
        while v!=source:
            u=parent[v];chain.append((u,v));v=u
        delta=min(residual[u][v] for u,v in chain)
        for u,v in chain:
            residual[u][v]-=delta;residual[v][u]+=delta
        flow+=delta
    return flow


def matrix(text):
    if not re.fullmatch(r"\[\s*(?:\[[^\[\]]+\]\s*,\s*)*\[[^\[\]]+\]\s*\]",text):raise ValueError("invalid matrix syntax")
    return tuple(seq(v) for v in re.findall(SEQ,text))


def linear(text):
    p=_poly(text)
    if p.keys()-{"","x","y"}:raise ValueError("not linear")
    return p.get("x",F(0)),p.get("y",F(0)),p.get("",F(0))


def linear_task(q,choices):
    # Mathematical grammar only; all supplied constraints are parsed, not sampled.
    m=re.fullmatch(r"(?:(?:linear|integer) programming(?: problem)?[: ]+)?(maximize|minimize)\s+(?:[zf]\s*=\s*)?(.+?)\s*(?:,?\s*subject to\s*:?\s*)(.+?)\s*[.;]\s*"+ASK+r"(optimal (?:objective )?value|(?:maximum|minimum) (?:objective )?value|optimal (?:point|solution))",q)
    if not m:return None
    obj=linear(m[2]); constraints=[]
    raw_constraints=re.sub(r"x\s*,\s*y\s*>=\s*0", "x>=0;y>=0",m[3])
    raw_constraints=re.sub(r"x\s*,\s*y\s+nonnegative","x>=0;y>=0",raw_constraints)
    for raw in re.split(r"\s*[;,]\s*",raw_constraints):
        if raw.strip() in ("x and y >= 0","x,y >= 0","x and y nonnegative","x,y nonnegative","x >= 0 and y >= 0"):
            constraints.extend(((-F(1),F(0),F(0)),(F(0),-F(1),F(0))));continue
        r=re.fullmatch(r"(.+?)(<=|>=|≤|≥|=)(.+)",raw)
        if not r:return None
        a,b,c=linear(r[1]);d,e,f=linear(r[3])
        a,b,c=a-d,b-e,f-c
        if r[2] in ("<=","≤","="):constraints.append((a,b,c))
        if r[2] in (">=","≥","="):constraints.append((-a,-b,-c))
    if q.startswith("integer programming"):
        from math import ceil,floor
        lower=tuple(ceil(lp2(e,constraints,False)[0]) for e in ((1,0),(0,1)))
        upper=tuple(floor(lp2(e,constraints,True)[0]) for e in ((1,0),(0,1)))
        val,opt=bounded_integer_lp(obj[:2],constraints,lower,upper,m[1]=="maximize")
        pts=f"integer box {lower}..{upper}"
    else:
        val,opt,pts=lp2(obj[:2],constraints,m[1]=="maximize")
    val+=obj[2]
    trace=f"objective={obj}; halfspaces={constraints}; feasible vertices={pts}; optimum={val}; locations={opt}"
    if m[4].endswith(("point","solution")):
        if len(opt)!=1:return None
        return vector_result("optimize_linear_point",trace,opt[0],choices)
    return result("optimize_linear_value",trace,val,choices)


def infer(question,choices):
    q=clean(question).replace("≥",">=").replace("≤","<=")
    if len(q)>12000 or re.search(r"\b(?:except|not|unless)\b",q):return None
    try:
        if "subject to" in q and re.search(r"\b(?:maximize|minimize)\b",q):
            return linear_task(q,choices)
        if "knapsack" in q and re.search(ASK+r"(?:maximum|optimal) (?:total )?(?:value|profit)",q):
            if not re.search(r"\b(?:fractional|0[-/]1|zero[- ]one)\b",q):return None
            w=field_vector(q,"(?:item )?weights");v=field_vector(q,"(?:item )?(?:values|profits)")
            cap=field(q,"(?:knapsack )?capacity")
            value,taken=knapsack(w,v,cap,"fractional" in q)
            return result("optimize_knapsack",f"weights={w}; values={v}; cap={cap}; fractional={'fractional' in q}; taken={taken}; optimum={value}",value,choices)
        if "assignment problem" in q:
            ask=re.search(ASK+r"(minimum|maximum) (?:total )?(cost|profit|value)",q)
            m=re.search(r"\b(?:cost|profit|value) matrix\s*[:=]\s*(\[\s*(?:\[[^\[\]]+\]\s*,\s*)*\[[^\[\]]+\]\s*\])",q)
            if not ask or not m:return None
            a=matrix(m[1]);value=assignment(a,ask[1]=="maximum")
            return result("optimize_assignment",f"costs={a}; assignment exactly one per row and column; optimum={value}",value,choices)
        if "weighted interval scheduling" in q and re.search(ASK+r"(?:maximum|optimal) (?:total )?(?:weight|value|profit)",q):
            m=re.search(r"\b(?:start|start time),\s*(?:finish|end|finish time|end time),\s*(?:weight|value|profit)\s*\)?\s*[:=]\s*\[\s*((?:\([^()]+\)\s*,?\s*){1,250})\s*\]",q)
            if not m:return None
            a=tuple(seq("["+s+"]") for s in re.findall(r"\(([^()]+)\)",m[1]))
            if any(len(t)!=3 for t in a):return None
            value=weighted_intervals(a)
            return result("optimize_intervals",f"tasks={a}; finish <= next start; Bellman include/exclude optimum={value}",value,choices)
        if ("max flow" in q or "maximum flow" in q) and "directed" in q and re.search(ASK+r"(?:maximum|max) flow",q):
            m=re.search(r"\b(?:arcs|edges)\s*\(from,\s*to,\s*capacity\)\s*[:=]\s*\[\s*((?:\([^()]+\)\s*,?\s*){1,1000})\s*\]",q)
            src=re.search(r"\bsource\s*[:=]\s*([a-z0-9]+)\b",q);dst=re.search(r"\bsink\s*[:=]\s*([a-z0-9]+)\b",q)
            if not m or not src or not dst:return None
            a=[]
            for s in re.findall(r"\(([^()]+)\)",m[1]):
                u,v,c=(x.strip() for x in s.split(","))
                if not re.fullmatch(r"[a-z0-9]+",u) or not re.fullmatch(r"[a-z0-9]+",v):return None
                a.append((u,v,number(c)))
            value=max_flow(a,src[1],dst[1])
            return result("optimize_max_flow",f"directed edges={a}; source={src[1]}; sink={dst[1]}; residual augmentations total={value}",value,choices)
    except (ValueError,TypeError,ArithmeticError,IndexError,KeyError):
        return None
