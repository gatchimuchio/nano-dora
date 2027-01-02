# SPDX-License-Identifier: Apache-2.0
"""Bounded real linear feasibility and optimization on exact rational vertices.

A finite explicit box closes the continuous feasible set. Every vertex is
constructed from independent active constraint systems and substituted into
all inequalities. Thus no numerical tolerance, choice-guided trial, or
unstated boundedness assumption enters the optimum.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb
import re
from mmlu_r46_reasoning_common import V,N,REL,number,numbers,distinct_names,query_body,op,safe_infer,cmp
from mmlu_r45_matrix_ops import solve_linear,rank,det
from mmlu_r45_verbal_linear_ops import expr

def dot(a,b):return sum(x*y for x,y in zip(a,b))

class LP:
    def __init__(self,p):
        z=re.fullmatch(r'the bounded linear optimization variables are (.+)',p[0])
        if not z:raise ValueError('explicit bounded LP boundary')
        self.K=distinct_names(z[1],limit=6);self.I={k:i for i,k in enumerate(self.K)};self.n=len(self.K);self.box={};self.rows=[];self.O={};self.named=set()
        for s in p[1:]:
            if z:=re.fullmatch(r'variable ('+V+r') is between ('+N+r') and ('+N+r') inclusive',s):
                k,a,b=z.groups();a,b=number(a),number(b)
                if k not in self.I or k in self.box or a>b:raise ValueError('invalid bound')
                self.box[k]=(a,b);continue
            if z:=re.fullmatch(r'objective ('+V+r') is (.+)',s):
                k,t=z.groups()
                if k in self.O:raise ValueError('duplicate objective')
                self.O[k]=self.affine(t);continue
            if z:=re.fullmatch(r'objective ('+V+r') has coefficients (.+)',s):
                k,t=z.groups();a=numbers(t,6)
                if k in self.O or len(a)!=self.n:raise ValueError('invalid objective')
                self.O[k]=(a,F(0));continue
            z=re.fullmatch(r'(?:constraint ('+V+r') is )?(.+?) (is at most|is at least|is equal to|equals|<=|>=|=) (.+)',s)
            if not z:raise ValueError('unrecognized linear constraint')
            k,l,r,t=z.groups()
            if k is None:k='c'+str(len(self.rows)+1)
            if k in self.named or k.startswith('bound_'):raise ValueError('duplicate/reserved constraint')
            self.named.add(k);a,c=self.affine(l);b,d=self.affine(t);a=tuple(x-y for x,y in zip(a,b));v=d-c
            self.add(k,a,v,r)
        if set(self.box)!=set(self.K):raise ValueError('every real variable needs finite explicit bounds')
        for k,(lo,hi) in self.box.items():
            a=tuple(F(i==self.I[k]) for i in range(self.n));self.add('bound_'+k+'_upper',a,hi,'<=');self.add('bound_'+k+'_lower',a,lo,'>=')
        if len(self.rows)>28 or comb(len(self.rows),self.n)>120000:raise ValueError('vertex enumeration budget')
        self.vertices=set()
        for group in combinations(self.rows,self.n):
            A=tuple(a for _,a,b in group);B=tuple((b,) for _,a,b in group)
            t,x,_=solve_linear(A,B)
            if x is not None:
                v=tuple(r[0] for r in x)
                if self.feasible(v):self.vertices.add(v)
        self.vertices=tuple(sorted(self.vertices))
    def affine(self,t):
        if t.startswith('coefficients '):
            a=numbers(t[13:],6)
            if len(a)!=self.n:raise ValueError('invalid coefficients')
            return a,F(0)
        a,b=expr(t)
        if not set(a)<=set(self.K):raise ValueError('unknown LP variable')
        return tuple(a.get(k,F(0)) for k in self.K),b
    def add(self,k,a,b,r):
        if r in ('<=','is at most','=','','equals','is equal to'):self.rows.append((k,a,b))
        if r in ('>=','is at least','=','equals','is equal to'):self.rows.append((k,tuple(-x for x in a),-b))
    def feasible(self,v):return len(v)==self.n and all(dot(a,v)<=b for _,a,b in self.rows)
    def score(self,t):
        if t.startswith('objective '):
            k=t[10:];a,b=self.O[k]
        else:a,b=self.affine(t)
        return lambda v:dot(a,v)+b
    def active(self,v):return frozenset(k for k,a,b in self.rows if dot(a,v)==b)
    def optimum(self,t,high):
        f=self.score(t);best=(max if high else min)(f(v) for v in self.vertices);return best,tuple(v for v in self.vertices if f(v)==best)
    def dimension(self,V):
        if not V:raise ValueError('empty feasible set')
        if len(V)==1:return 0
        return rank(tuple(tuple(a-b for a,b in zip(v,V[0])) for v in V[1:]))

def hull(pts):
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if len(pts)<3:return pts
    lo=[];hi=[]
    for p in pts:
        while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0:lo.pop()
        lo.append(p)
    for p in pts[::-1]:
        while len(hi)>=2 and cross(hi[-2],hi[-1],p)<=0:hi.pop()
        hi.append(p)
    return lo[:-1]+hi[:-1]

def solve(p,q):
    P=LP(p);Vx=P.vertices;query=query_body(q);trace=f'closed real box={P.box}; inequalities={P.rows}; exact vertices={Vx}'
    def ret(k,v,kind='number'):return op('linear_opt_'+k,v,trace,kind)
    if q in ('is the linear system feasible','is the feasible region nonempty'):return ret('feasible',bool(Vx),'bool')
    if query=='number of vertices of the feasible region':return ret('vertex_count',len(Vx))
    if z:=re.fullmatch(r'is point (.+) feasible',q):
        v=numbers(z[1],6)
        if len(v)!=P.n:return None
        return ret('point_feasible',P.feasible(v),'bool')
    if not Vx:return None
    if query=='dimension of the feasible region':return ret('affine_dimension',P.dimension(Vx))
    if query=='centroid of the vertices':return ret('vertex_centroid',tuple(sum(v[i] for v in Vx)/len(Vx) for i in range(P.n)),'numeric_list')
    if query=='number of constraints active at every feasible point':return ret('always_active_count',len(frozenset.intersection(*(P.active(v) for v in Vx))))
    if query=='constraints active at every feasible point':return ret('always_active',frozenset.intersection(*(P.active(v) for v in Vx)),'set')
    if query=='constraints active at some vertex':return ret('potentially_active',frozenset.union(*(P.active(v) for v in Vx)),'set')
    if query=='area of the feasible region':
        if P.n!=2:return None
        H=hull(Vx);return ret('polygon_area',abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(H,H[1:]+H[:1])))/2)
    if z:=re.fullmatch(r'(minimum|maximum) of (.+)',query):
        k,t=z.groups();v,_=P.optimum(t,k=='maximum');return ret('objective_'+k,v)
    if z:=re.fullmatch(r'(minimum|maximum) attainable value of variable ('+V+r')',query):
        k,t=z.groups();v,_=P.optimum(t,k=='maximum');return ret('projection_'+k,v)
    if z:=re.fullmatch(r'(?:does|is) (.+) have a unique (minimizer|maximizer)',q):
        t,k=z.groups();_,pts=P.optimum(t,k=='maximizer');return ret('unique_optimum',len(pts)==1,'bool')
    if z:=re.fullmatch(r'(minimizing|maximizing) point for (.+)',query):
        k,t=z.groups();_,pts=P.optimum(t,k=='maximizing');return ret('optimizer',pts[0],'numeric_list') if len(pts)==1 else None
    if z:=re.fullmatch(r'(number of optimal vertices|dimension of the optimal face|constraints active at every optimum|number of constraints active at every optimum) when (minimizing|maximizing) (.+)',query):
        k,m,t=z.groups();_,pts=P.optimum(t,m=='maximizing')
        if k=='number of optimal vertices':return ret('optimal_vertex_count',len(pts))
        if k=='dimension of the optimal face':return ret('optimal_face_dimension',P.dimension(pts))
        a=frozenset.intersection(*(P.active(v) for v in pts))
        return ret('optimal_active_count',len(a)) if k.startswith('number') else ret('optimal_active',a,'set')
    if z:=re.fullmatch(r'lexicographic optimum point when (minimizing|maximizing) (.+) then (minimizing|maximizing) (.+)',query):
        k,a,l,b=z.groups();_,pts=P.optimum(a,k=='maximizing');f=P.score(b);v=(max if l=='maximizing' else min)(f(x) for x in pts);pts=[x for x in pts if f(x)==v]
        return ret('lexicographic_optimizer',pts[0],'numeric_list') if len(pts)==1 else None
    if z:=re.fullmatch(r'(?:is|does) point (.+) (?:a vertex|lie at a vertex)',q):
        v=numbers(z[1],6)
        if len(v)!=P.n:return None
        return ret('point_is_vertex',v in Vx,'bool')
    if z:=re.fullmatch(r'(number of active constraints|active constraints) at point (.+)',query):
        k,t=z.groups();v=numbers(t,6)
        if not P.feasible(v):return None
        a=P.active(v);return ret('active_count',len(a)) if k.startswith('number') else ret('active_set',a,'set')
    if z:=re.fullmatch(r'(minimum|maximum) slack of constraint ('+V+r')',query):
        k,t=z.groups();rows=[(a,b) for x,a,b in P.rows if x==t]
        if len(rows)!=1:return None
        a,b=rows[0];return ret('slack_'+k,(max if k=='maximum' else min)(b-dot(a,v) for v in Vx))
    if z:=re.fullmatch(r'is constraint ('+V+r') active at every optimum when (minimizing|maximizing) (.+)',q):
        k,m,t=z.groups();_,pts=P.optimum(t,m=='maximizing')
        if k not in {x for x,a,b in P.rows}:return None
        return ret('constraint_active_at_optimum',all(k in P.active(v) for v in pts),'bool')
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
