# SPDX-License-Identifier: Apache-2.0
"""Complete discrete optimization models: knapsack, set systems, assignments.

All feasible subsets or injective assignments are generated independently of
answers. Cost, benefit, coverage, regret and Pareto constraints are evaluated
on the same closed feasible family, including optimum multiplicity and ties.
"""
from fractions import Fraction as F
from itertools import combinations,permutations
from math import factorial
from collections import Counter
import re
from mmlu_r46_reasoning_common import V,N,distinct_names,number,numbers,number_matrix,query_body,op,safe_infer,extrema

def subsets(K):
    for n in range(len(K)+1):
        for s in combinations(K,n):yield frozenset(s)

def cands(K,high,measure,models):
    vals=[measure(m) for m in models];v=extrema(vals,high);return v,[m for m,x in zip(models,vals) if x==v]

def optimum(models,f,high):
    return cands(None,high,f,models)

def unique(xs):
    if len(xs)!=1:raise ValueError('ambiguous optimum')
    return xs[0]

class Knapsack:
    def __init__(self,p):
        z=re.fullmatch(r'the complete 0-1 knapsack has items (.+)',p[0])
        if not z:raise ValueError('not knapsack')
        self.K=distinct_names(z[1],limit=16);self.W={};self.V={};self.C=None;self.must=set();self.no=set();self.requires=[];self.conflicts=[];self.count=None
        for s in p[1:]:
            if z:=re.fullmatch(r'item ('+V+r') has weight ('+N+r') and value ('+N+r')',s):
                k,w,v=z.groups();w,v=number(w),number(v)
                if k in self.W or k not in self.K or w<0:raise ValueError('invalid item')
                self.W[k]=w;self.V[k]=v;continue
            if z:=re.fullmatch(r'(?:the )?capacity is ('+N+r')',s):
                if self.C is not None:raise ValueError('duplicate capacity')
                self.C=number(z[1]);continue
            if z:=re.fullmatch(r'(?:the )?mandatory items are (.+)',s):
                if self.must:raise ValueError('duplicate mandatory')
                self.must=set(distinct_names(z[1],empty=True));continue
            if z:=re.fullmatch(r'(?:the )?prohibited items are (.+)',s):
                if self.no:raise ValueError('duplicate prohibited')
                self.no=set(distinct_names(z[1],empty=True));continue
            if z:=re.fullmatch(r'item ('+V+r') requires item ('+V+r')',s):
                self.requires.append(z.groups());continue
            if z:=re.fullmatch(r'items ('+V+r') and ('+V+r') conflict',s):
                self.conflicts.append(z.groups());continue
            if z:=re.fullmatch(r'exactly (\d{1,2}) items must be selected',s):
                if self.count is not None:raise ValueError('duplicate cardinality')
                self.count=int(z[1]);continue
            raise ValueError('unparsed knapsack premise')
        if set(self.W)!=set(self.K) or self.C is None or self.C<0 or not (self.must|self.no|{k for e in self.requires+self.conflicts for k in e})<=set(self.K):raise ValueError('incomplete knapsack')
        self.F=[s for s in subsets(self.K) if self.must<=s and not s&self.no and self.weight(s)<=self.C and (self.count is None or len(s)==self.count) and all(a not in s or b in s for a,b in self.requires) and all(not (a in s and b in s) for a,b in self.conflicts)]
    def weight(self,s):return sum(self.W[k] for k in s)
    def value(self,s):return sum(self.V[k] for k in s)
    def pareto(self):
        # Pareto on (weight minimized, value maximized); group equal pairs.
        seen=set((self.weight(s),self.value(s)) for s in self.F);best=None;front=set()
        for w,v in sorted(seen,key=lambda x:(x[0],-x[1])):
            if best is None or v>best:front.add((w,v));best=v
        return front

def knapsack(p,q):
    k=Knapsack(p);query=query_body(q);trace=f'closed 0-1 subsets; weights={k.W}; values={k.V}; capacity={k.C}; feasible subset count={len(k.F)}'
    def ret(n,v,kind='number'):return op('knapsack_'+n,v,trace,kind)
    if q=='is there a feasible selection':return ret('feasible',bool(k.F),'bool')
    if query=='number of feasible selections':return ret('feasible_count',len(k.F))
    if not k.F:return None
    if query in ('maximum total value','minimum total value','maximum feasible weight','minimum feasible weight','maximum number of selected items','minimum number of selected items'):
        mode=query.split()[0];f=k.value if 'value' in query else k.weight if 'weight' in query else len
        return ret(query.replace(' ','_'),optimum(k.F,f,mode=='maximum')[0])
    best,opts=optimum(k.F,k.value,True)
    if query=='number of maximum-value selections':return ret('optimal_count',len(opts))
    if query=='unique maximum-value selection':return ret('unique_optimal_set',unique(opts),'set')
    if query=='minimum weight among maximum-value selections':return ret('optimal_minimum_weight',min(map(k.weight,opts)))
    if query=='maximum weight among maximum-value selections':return ret('optimal_maximum_weight',max(map(k.weight,opts)))
    if query=='maximum-value selection of minimum weight':return ret('canonical_lexicographic_optimum',unique(optimum(opts,k.weight,False)[1]),'set')
    if query=='unused capacity in the lightest maximum-value selection':return ret('optimal_slack',k.C-min(map(k.weight,opts)))
    if query=='items in every maximum-value selection':return ret('optimal_mandatory',frozenset.intersection(*opts),'set')
    if query=='items in any maximum-value selection':return ret('optimal_possible',frozenset.union(*opts),'set')
    if query=='items in no maximum-value selection':return ret('optimal_excluded',frozenset(k.K)-frozenset.union(*opts),'set')
    if query=='number of distinct pareto-optimal weight-value pairs':return ret('pareto_frontier_count',len(k.pareto()))
    if query=='number of pareto-optimal selections':
        f=k.pareto();return ret('pareto_solution_count',sum((k.weight(s),k.value(s)) in f for s in k.F))
    if z:=re.fullmatch(r'(minimum weight to achieve value at least|number of feasible selections worth at least) ('+N+r')',query):
        mode,v=z.groups();v=number(v);xs=[s for s in k.F if k.value(s)>=v]
        return ret('threshold_minimum_weight',min(map(k.weight,xs))) if mode.startswith('minimum') else ret('threshold_count',len(xs))
    if z:=re.fullmatch(r'(maximum value with|maximum value without|marginal loss from excluding) item ('+V+r')',query):
        mode,a=z.groups()
        if a not in k.K:return None
        xs=[s for s in k.F if (a in s)==(mode=='maximum value with')];v=max(map(k.value,xs))
        return ret('forced_item_value' if mode=='maximum value with' else 'excluded_item_value' if mode=='maximum value without' else 'exclusion_loss',best-v if mode.startswith('marginal') else v)
    if z:=re.fullmatch(r'can items (.+) form a feasible selection',q):
        s=frozenset(distinct_names(z[1],empty=True,limit=16))
        if not s<=set(k.K):return None
        return ret('selection_feasibility',s in k.F,'bool')
    if z:=re.fullmatch(r'(total value|total weight|unused capacity) of selection (.+)',query):
        mode,t=z.groups();s=frozenset(distinct_names(t,empty=True,limit=16))
        if s not in k.F:return None
        return ret('selection_'+mode.replace(' ','_'),k.value(s) if mode=='total value' else k.weight(s) if mode=='total weight' else k.C-k.weight(s))
    return None

class SetSystem:
    def __init__(self,p):
        z=re.fullmatch(r'the complete set-cover universe is (.+)',p[0])
        if not z:raise ValueError('no closed set system')
        self.U=frozenset(distinct_names(z[1],limit=36));self.D={};self.cost={};self.budget=None
        for s in p[1:]:
            if z:=re.fullmatch(r'covering set ('+V+r') contains (.+) and costs ('+N+r')',s):
                k,t,c=z.groups();a=frozenset(distinct_names(t,empty=True,limit=36));c=number(c)
                if k in self.D or not a<=self.U or c<0:raise ValueError('invalid set or cost')
                self.D[k]=a;self.cost[k]=c;continue
            if z:=re.fullmatch(r'(?:the )?budget is ('+N+r')',s):
                if self.budget is not None:raise ValueError('duplicate budget')
                self.budget=number(z[1])
                if self.budget<0:raise ValueError('negative budget')
                continue
            raise ValueError('unparsed set-system premise')
        if not 1<=len(self.D)<=16:raise ValueError('bounded complete candidate sets required')
        self.K=tuple(self.D);self.F=[s for s in subsets(self.K) if self.budget is None or self.price(s)<=self.budget]
        self.covers=[s for s in self.F if self.cover(s)==self.U];self.packings=[s for s in self.F if self.disjoint(s)];self.exacts=[s for s in self.covers if self.disjoint(s)]
    def price(self,s):return sum(self.cost[k] for k in s)
    def cover(self,s):return frozenset().union(*(self.D[k] for k in s))
    def disjoint(self,s):return sum(len(self.D[k]) for k in s)==len(self.cover(s))

def set_system(p,q):
    s=SetSystem(p);trace=f'universe={s.U}; sets={s.D}; costs={s.cost}; feasible={len(s.F)}; covers={len(s.covers)}; packings={len(s.packings)}; exact_covers={len(s.exacts)}';query=query_body(q)
    def ret(k,v,kind='number'):return op('set_system_'+k,v,trace,kind)
    if q in ('is the universe coverable','does an exact cover exist'):return ret('cover_exists' if q.startswith('is') else 'exact_cover_exists',bool(s.covers if q.startswith('is') else s.exacts),'bool')
    if query in ('number of covers','number of exact covers','number of packings','number of feasible selections'):
        return ret(query.replace(' ','_'),len({'number of covers':s.covers,'number of exact covers':s.exacts,'number of packings':s.packings,'number of feasible selections':s.F}[query]))
    if query in ('minimum number of sets in a cover','minimum cost of a cover','minimum cost of an exact cover','maximum number of pairwise disjoint sets','maximum coverage by a packing','maximum coverage under the budget','maximum coverage by any feasible selection'):
        mode,models,f,high={
          'minimum number of sets in a cover':('cover_cardinality',s.covers,len,False),'minimum cost of a cover':('cover_cost',s.covers,s.price,False),
          'minimum cost of an exact cover':('exact_cover_cost',s.exacts,s.price,False),'maximum number of pairwise disjoint sets':('packing_cardinality',s.packings,len,True),
          'maximum coverage by a packing':('packing_coverage',s.packings,lambda t:len(s.cover(t)),True),'maximum coverage under the budget':('budget_coverage',s.F,lambda t:len(s.cover(t)),True),
          'maximum coverage by any feasible selection':('feasible_coverage',s.F,lambda t:len(s.cover(t)),True)}[query]
        return ret(mode,optimum(models,f,high)[0])
    if query in ('minimum-cost cover','minimum-cardinality cover','minimum-cost exact cover','maximum-cardinality packing','maximum-coverage packing','maximum-coverage selection'):
        models,f,high={'minimum-cost cover':(s.covers,s.price,False),'minimum-cardinality cover':(s.covers,len,False),'minimum-cost exact cover':(s.exacts,s.price,False),
         'maximum-cardinality packing':(s.packings,len,True),'maximum-coverage packing':(s.packings,lambda t:len(s.cover(t)),True),'maximum-coverage selection':(s.F,lambda t:len(s.cover(t)),True)}[query]
        return ret(query.replace(' ','_').replace('-','_'),unique(optimum(models,f,high)[1]),'set')
    if query in ('number of minimum-cost covers','number of minimum-cardinality covers','number of minimum-cost exact covers','number of maximum-cardinality packings'):
        models,f,high={'number of minimum-cost covers':(s.covers,s.price,False),'number of minimum-cardinality covers':(s.covers,len,False),'number of minimum-cost exact covers':(s.exacts,s.price,False),'number of maximum-cardinality packings':(s.packings,len,True)}[query]
        return ret(query.replace(' ','_').replace('-','_'),len(optimum(models,f,high)[1]))
    if query in ('sets in every minimum-cost cover','sets in any minimum-cost cover'):
        opts=optimum(s.covers,s.price,False)[1];v=(frozenset.intersection if query.startswith('sets in every') else frozenset.union)(*opts)
        return ret('optimal_essential_sets' if query.startswith('sets in every') else 'optimal_possible_sets',v,'set')
    if query in ('number of inclusion-minimal covers','number of inclusion-maximal packings'):
        if query.startswith('number of inclusion-minimal'):
            v=sum(all(s.cover(x-{k})!=s.U for k in x) for x in s.covers)
        else:
            eligible=set(s.F);pk=set(s.packings);v=sum(all(x|{k} not in pk for k in s.K if k not in x) for x in s.packings)
        return ret(query.replace(' ','_').replace('-','_'),v)
    if z:=re.fullmatch(r'(?:coverage size|covered elements|uncovered elements|total cost) of selection (.+)',query):
        t=frozenset(distinct_names(z[1],empty=True,limit=16))
        if t not in s.F:return None
        if query.startswith('coverage size'):return ret('selection_coverage',len(s.cover(t)))
        if query.startswith('covered elements'):return ret('selection_covered_elements',s.cover(t),'set')
        if query.startswith('uncovered elements'):return ret('selection_uncovered_elements',s.U-s.cover(t),'set')
        return ret('selection_cost',s.price(t))
    if z:=re.fullmatch(r'number of sets covering element ('+V+r')',query):
        a=z[1]
        if a not in s.U:return None
        return ret('element_multiplicity',sum(a in v for v in s.D.values()))
    if z:=re.fullmatch(r'maximum coverage using at most (\d{1,2}) sets',query):
        n=int(z[1]);return ret('cardinality_bounded_coverage',max(len(s.cover(x)) for x in s.F if len(x)<=n))
    if z:=re.fullmatch(r'minimum cost to cover at least (\d{1,2}) elements',query):
        n=int(z[1]);return ret('partial_cover_cost',min(s.price(x) for x in s.F if len(s.cover(x))>=n))
    if z:=re.fullmatch(r'(?:is|does) selection (.+?) (?:constitute|form|a|is a) (?:an? )?(exact cover|cover|packing)',q):
        a,k=z.groups();x=frozenset(distinct_names(a,empty=True,limit=16))
        if not x<=set(s.K):return None
        return ret('selection_'+k.replace(' ','_'),x in {'cover':s.covers,'exact cover':s.exacts,'packing':s.packings}[k],'bool')
    return None

class Assignment:
    def __init__(self,p):
        z=re.fullmatch(r'the complete assignment problem has workers (.+)',p[0])
        if not z:raise ValueError('assignment boundary')
        self.W=distinct_names(z[1],limit=8);self.J=None;self.C=None;self.blocked=set();rows={}
        for s in p[1:]:
            if z:=re.fullmatch(r'(?:the complete )?jobs are (.+)',s):
                if self.J is not None:raise ValueError('duplicate job inventory')
                self.J=distinct_names(z[1],limit=9);continue
            if z:=re.fullmatch(r'(?:the )?cost matrix is (.+)',s):
                if self.C is not None or rows:raise ValueError('duplicate costs')
                self.C=number_matrix(z[1]);continue
            if z:=re.fullmatch(r'worker ('+V+r') has costs (.+) in job order',s):
                k,t=z.groups()
                if k not in self.W or k in rows or self.C is not None:raise ValueError('invalid row')
                rows[k]=numbers(t,9);continue
            if z:=re.fullmatch(r'worker ('+V+r') cannot do job ('+V+r')',s):
                if z.groups() in self.blocked:raise ValueError('duplicate restriction')
                self.blocked.add(z.groups());continue
            raise ValueError('unrecognized assignment premise')
        if self.J is None or len(self.J)<len(self.W):raise ValueError('insufficient jobs')
        if self.C is None:
            if set(rows)!=set(self.W):raise ValueError('missing costs')
            self.C=tuple(rows[x] for x in self.W)
        if len(self.C)!=len(self.W) or any(len(r)!=len(self.J) for r in self.C) or any(a not in self.W or b not in self.J for a,b in self.blocked):raise ValueError('incompatible assignment')
        if factorial(len(self.J))//factorial(len(self.J)-len(self.W))>400000:raise ValueError('assignment budget')
        self.F=[t for t in permutations(self.J,len(self.W)) if not any((w,j) in self.blocked for w,j in zip(self.W,t))];self.costs={w:dict(zip(self.J,r)) for w,r in zip(self.W,self.C)}
    def entries(self,s):return tuple(self.costs[w][j] for w,j in zip(self.W,s))
    def total(self,s):return sum(self.entries(s))
    def maxcost(self,s):return max(self.entries(s))
    def mincost(self,s):return min(self.entries(s))
    def pairs(self,s):return frozenset(zip(self.W,s))

def assignment(p,q):
    a=Assignment(p);trace=f'workers={a.W}; jobs={a.J}; complete costs={a.C}; blocked={a.blocked}; feasible injective assignments={len(a.F)}';query=query_body(q)
    def ret(k,v,kind='number'):return op('assignment_'+k,v,trace,kind)
    if q=='is a complete assignment possible':return ret('feasible',bool(a.F),'bool')
    if query=='number of feasible complete assignments':return ret('feasible_count',len(a.F))
    if not a.F:return None
    minv,mini=optimum(a.F,a.total,False);maxv,maxi=optimum(a.F,a.total,True)
    if query in ('minimum total assignment cost','maximum total assignment cost','minimum maximum individual cost','maximum minimum individual cost','minimum individual cost range','number of minimum-cost assignments','number of maximum-cost assignments','number of bottleneck-optimal assignments'):
        f={'minimum total assignment cost':lambda:minv,'maximum total assignment cost':lambda:maxv,'minimum maximum individual cost':lambda:optimum(a.F,a.maxcost,False)[0],
           'maximum minimum individual cost':lambda:optimum(a.F,a.mincost,True)[0],'minimum individual cost range':lambda:min(a.maxcost(t)-a.mincost(t) for t in a.F),
           'number of minimum-cost assignments':lambda:len(mini),'number of maximum-cost assignments':lambda:len(maxi),'number of bottleneck-optimal assignments':lambda:len(optimum(a.F,a.maxcost,False)[1])}[query]
        return ret(query.replace(' ','_').replace('-','_'),f())
    if query in ('minimum-cost assignment','maximum-cost assignment','bottleneck-optimal assignment'):
        xs=mini if query=='minimum-cost assignment' else maxi if query=='maximum-cost assignment' else optimum(a.F,a.maxcost,False)[1]
        return ret(query.replace('-','_').replace(' ','_'),a.pairs(unique(xs)),'pairs')
    if query in ('pairs in every minimum-cost assignment','pairs in any minimum-cost assignment','pairs in no minimum-cost assignment'):
        v=frozenset.union(*(a.pairs(t) for t in mini));allpairs=frozenset.intersection(*(a.pairs(t) for t in mini))
        return ret('optimal_forced_pairs' if query.startswith('pairs in every') else 'optimal_possible_pairs' if query.startswith('pairs in any') else 'optimal_excluded_pairs',allpairs if query.startswith('pairs in every') else v if query.startswith('pairs in any') else frozenset((w,j) for w in a.W for j in a.J)-v,'pairs')
    if z:=re.fullmatch(r'job of worker ('+V+r') in every minimum-cost assignment',query):
        i=a.W.index(z[1]);v={x[i] for x in mini};return ret('worker_forced_job',unique(tuple(v)),'symbol')
    if z:=re.fullmatch(r'(minimum total cost|maximum total cost|number of feasible assignments) with worker ('+V+r') assigned to job ('+V+r')',query):
        k,w,j=z.groups();i=a.W.index(w)
        if j not in a.J:return None
        xs=[s for s in a.F if s[i]==j]
        if k.startswith('number'):return ret('conditioned_assignment_count',len(xs))
        return ret('conditioned_minimum_cost' if k.startswith('minimum') else 'conditioned_maximum_cost',optimum(xs,a.total,k.startswith('maximum'))[0])
    if z:=re.fullmatch(r'cost increase from prohibiting worker ('+V+r') from job ('+V+r')',query):
        w,j=z.groups();i=a.W.index(w)
        if j not in a.J:return None
        return ret('restriction_cost',min(a.total(x) for x in a.F if x[i]!=j)-minv)
    if z:=re.fullmatch(r'number of feasible assignments with total cost at most ('+N+r')',query):
        n=number(z[1]);return ret('threshold_assignment_count',sum(a.total(x)<=n for x in a.F))
    if z:=re.fullmatch(r'(?:is|does) the assignment (.+) (?:feasible|satisfy all restrictions)',q):
        t=distinct_names(z[1],limit=9)
        if any(x not in a.J for x in t) or len(t)!=len(a.W):return None
        return ret('assignment_feasibility',t in a.F,'bool')
    if query=='second-smallest distinct total assignment cost':
        v=sorted({a.total(x) for x in a.F});return ret('second_distinct_cost',v[1])
    return None

def solve(p,q):
    if p[0].startswith('the complete 0-1 knapsack '):return knapsack(p,q)
    if p[0].startswith('the complete set-cover universe '):return set_system(p,q)
    if p[0].startswith('the complete assignment problem '):return assignment(p,q)
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
