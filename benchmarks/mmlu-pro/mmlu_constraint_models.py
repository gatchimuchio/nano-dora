# SPDX-License-Identifier: Apache-2.0
"""Bounded constraint satisfaction and exact finite combinatorial models."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
import re

from mmlu_model_support import ASK, SEQ, NUM, clean, field, field_vector, seq, result


def literal_cnf_count(variables, clauses):
    """Count models over all declared variables; signed literals are DIMACS integers."""
    if not 0<=variables<=24 or len(clauses)>200 or any(abs(v)>variables or not v for c in clauses for v in c):
        raise ValueError("invalid CNF")
    # Each clause represented by positive and negative masks.
    masks=[]
    for c in clauses:
        p=n=0
        for x in c:
            if x>0:p|=1<<(x-1)
            else:n|=1<<(-x-1)
        if not p&n:masks.append((p,n))
    nodes=0
    @lru_cache(maxsize=262144)
    def models(active,true,false):
        nonlocal nodes
        nodes+=1
        if nodes>262144:raise ValueError("CNF search budget")
        # Drop true clauses; remove assigned false literals.
        if any(p&~false==n&~true==0 for p,n in active):return 0
        reduced=[]
        for p,n in active:
            if p&true or n&false:continue
            a,b=p&~false,n&~true
            if not a|b:return 0
            reduced.append((a,b))
        if not reduced:return 1<<(variables-(true|false).bit_count())
        a,b=min(reduced,key=lambda m:(m[0]|m[1]).bit_count())
        v=(a|b)&-(a|b)
        if (a|b).bit_count()==1:
            return models(tuple(reduced),true|v,false) if a else models(tuple(reduced),true,false|v)
        # Complete deterministic binary branch, with assignment state in memo key.
        return models(tuple(reduced),true|v,false)+models(tuple(reduced),true,false|v)
    return models(tuple(masks),0,0)


def coloring_count(vertices,edges,k):
    if not 1<=vertices<=16 or not 1<=k<=16 or k**vertices>4_000_000:
        raise ValueError("enumeration budget")
    neighbors=[set() for _ in range(vertices)]
    for u,v in edges:
        if not 0<=u<vertices or not 0<=v<vertices:raise ValueError("bad vertex")
        if u==v:return 0
        neighbors[u].add(v);neighbors[v].add(u)
    order=sorted(range(vertices),key=lambda i:(-len(neighbors[i]),i))
    assignment=[-1]*vertices
    def rec(i):
        if i==vertices:return 1
        v=order[i];used={assignment[j] for j in neighbors[v] if assignment[j]>=0}
        total=0
        for c in range(k):
            if c in used:continue
            assignment[v]=c;total+=rec(i+1)
        assignment[v]=-1
        return total
    return rec(0)


def topological_count(vertices, edges):
    if not 1<=vertices<=19:raise ValueError("topological budget")
    prereq=[0]*vertices
    for u,v in edges:
        if not 0<=u<vertices or not 0<=v<vertices or u==v:raise ValueError("invalid DAG edge")
        prereq[v]|=1<<u
    total=(1<<vertices)-1
    @lru_cache(None)
    def count(done):
        if done==total:return 1
        return sum(count(done|1<<v) for v in range(vertices) if not (done>>v&1) and prereq[v]&~done==0)
    return count(0)


def minimum_cover(universe,sets):
    if not 1<=len(universe)<=24 or len(sets)>24 or len(set(universe))!=len(universe):
        raise ValueError("invalid set cover")
    indices={v:k for k,v in enumerate(universe)}
    masks=[]
    for subset in sets:
        if set(subset)-indices.keys():raise ValueError("unknown set member")
        masks.append(sum(1<<indices[v] for v in set(subset)))
    target=(1<<len(universe))-1
    dp={0:0}
    for s in masks:
        nxt=dp.copy()
        for m,k in dp.items():
            c=m|s
            if k+1<nxt.get(c,len(masks)+1):nxt[c]=k+1
        dp=nxt
        if len(dp)>2**20:raise ValueError("set cover budget")
    if target not in dp:raise ValueError("not coverable")
    return dp[target]


def nqueens_count(n):
    if not 1<=n<=12:raise ValueError("n queens budget")
    full=(1<<n)-1
    def rec(cols,left,right):
        if cols==full:return 1
        available=full&~(cols|left|right);count=0
        while available:
            v=available&-available;available^=v
            count+=rec(cols|v,(left|v)<<1,(right|v)>>1)
        return count
    return rec(0,0,0)


def vectors(raw):
    if raw=="[]":return ()
    if not re.fullmatch(r"\[\s*(?:\[[^\[\]]*\]\s*,\s*)*\[[^\[\]]*\]\s*\]",raw):raise ValueError("invalid vector list")
    return tuple(seq(v) if v!="[]" else () for v in re.findall(r"\[[^\[\]]*\]",raw))


def infer(question,choices):
    q=clean(question)
    if len(q)>12000 or re.search(r"\b(?:except|unless)\b",q):return None
    try:
        if re.search(r"\b(?:cnf|conjunctive normal form)\b",q) and "clauses" in q:
            m=re.search(r"\b(\d+)\s+(?:boolean )?variables\b",q)
            c=re.search(r"\bclauses\s*[:=]\s*(\[\s*(?:\[[^\[\]]*\]\s*,\s*)*\[[^\[\]]*\]\s*\]|\[\])",q)
            if not m or not c or not re.search(r"\b(?:signed integer literals|dimacs|signed literals)\b",q):return None
            a=vectors(c[1])
            if any(v.denominator!=1 for cl in a for v in cl):return None
            cl=tuple(tuple(map(int,row)) for row in a)
            total=literal_cnf_count(int(m[1]),cl)
            if re.search(ASK+r"(?:number of )?(?:satisfying (?:assignments|valuations)|models)",q) or "how many satisfying" in q:
                return result("constraint_cnf_count",f"variables={m[1]}; clauses={cl}; DPLL unit propagation and branches; models={total}",total,choices)
            if re.search(r"\b(?:is (?:the |this )?formula satisfiable|determine (?:if|whether) .*satisfiable)\b",q):
                yes=("yes","satisfiable","true") if total else ("no","unsatisfiable","false")
                hits=[i for i,c in enumerate(choices) if clean(c) in yes]
                if len(hits)==1:return hits[0],"constraint_cnf_sat",f"variables={m[1]}; models={total}",str(bool(total))
        if re.search(r"\b(?:proper colou?rings?|topological (?:orderings?|sorts?))\b",q):
            n=re.search(r"\b(\d+)\s+vertices\b",q)
            a=re.search(r"\bedges\s*[:=]\s*\[\s*((?:\([^()]+\)\s*,?\s*)*)\s*\]",q)
            origin=re.search(r"\b(?:vertices (?:are )?(?:numbered|labeled|labelled) (?:from )?(0|1)(?:\s*(?:to|through|\.\.)\s*\d+)?|([01])[- ](?:based|indexed))\b",q)
            if not n or not a or not origin:return None
            base=int(origin[1] or origin[2]);edges=[]
            for s in re.findall(r"\(([^()]+)\)",a[1]):
                p=seq("["+s+"]")
                if len(p)!=2 or any(v.denominator!=1 for v in p):return None
                edges.append(tuple(int(v)-base for v in p))
            if re.search(r"\btopological (?:orderings?|sorts?)\b",q) and "directed" in q:
                val=topological_count(int(n[1]),edges)
                return result("constraint_topological_order",f"vertices={n[1]}; edges={edges}; DP over predecessor-satisfied subsets",val,choices)
            if re.search(r"\bproper colou?rings?\b",q) and "undirected" in q and re.search(r"\b(?:distinct|labeled|labelled) colou?rs\b",q):
                k=re.search(r"\b(\d+)\s+(?:distinct |labeled |labelled )?colou?rs\b",q)
                if not k:return None
                val=coloring_count(int(n[1]),edges,int(k[1]))
                return result("constraint_graph_coloring",f"vertices={n[1]}; edges={edges}; labeled colors={k[1]}; enumerate proper assignments",val,choices)
        if "set cover" in q and re.search(ASK+r"(?:minimum|smallest) (?:number of )?sets",q):
            u=field_vector(q,"universe")
            a=re.search(r"\b(?:collection of sets|candidate sets|sets)\s*[:=]\s*(\[\s*(?:\[[^\[\]]*\]\s*,\s*)*\[[^\[\]]*\]\s*\])",q)
            if not a:return None
            subsets=vectors(a[1]);value=minimum_cover(u,subsets)
            return result("constraint_min_cover",f"universe={u}; sets={subsets}; finite union-mask cover DP",value,choices)
        if re.search(r"\bqueens?\b",q) and re.search(r"\b(?:nonattacking|non-attacking)\b",q) and re.search(r"\b(?:distinct arrangements|number of arrangements|how many ways|number of solutions)\b",q):
            if "up to symmetry" in q or "rotations" in q or "reflections" in q:return None
            m=re.search(r"\b(\d+)\s*(?:x|×|by)\s*(\d+) (?:chess)?board\b",q);k=re.search(r"\b(\d+)\s+(?:nonattacking |non-attacking )?queens\b",q)
            if not m or not k or m[1]!=m[2] or m[1]!=k[1]:return None
            n=int(k[1]);value=nqueens_count(n)
            return result("constraint_nqueens",f"board={n}x{n}; queens={n}; bitmask column and diagonal search; count all placements",value,choices)
    except (ValueError,TypeError,ArithmeticError,IndexError,KeyError):return None
