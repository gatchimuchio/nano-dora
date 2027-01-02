# SPDX-License-Identifier: Apache-2.0
"""Closed finite-domain integer constraint algebra, relational composition.

All solutions are enumerated from premises, never candidate-conditioned. A
constraint can be an arithmetic expression, an extensional relation, an
all-different/order/count relation, or a bounded Boolean composition thereof.
Queries project, condition or optimize the same exact set of feasible models.
"""
from collections import Counter
from itertools import product
from math import prod
from fractions import Fraction as F
import re
from mmlu_r46_reasoning_common import (V,N,REL,cmp,distinct_names,number,intlist,integer,
    symbol,query_body,op,safe_infer,extrema)

class Expr:
    def __init__(self,scope,f):self.scope=frozenset(scope);self.f=f
    def __call__(self,m):return self.f(m)

def varlist(s,K):
    ks=distinct_names(s,limit=14)
    if not set(ks)<=K:raise ValueError('unknown variable')
    return ks

def expression(s,K,depth=0):
    if depth>6:raise ValueError('expression depth')
    s=s.strip().removeprefix('the ');rec=lambda x:expression(x,K,depth+1)
    if s in K:return Expr([s],lambda m:m[s])
    if re.fullmatch(N,s):
        n=number(s);return Expr([],lambda m:n)
    if z:=re.fullmatch(r'(sum of absolute values|sum of squares|sum|product|minimum|maximum|average|range|median|number of distinct values) of (.+)',s):
        k,t=z.groups();ns=varlist(t,K)
        fun={'sum':sum,'product':prod,'minimum':min,'maximum':max,'average':lambda a:F(sum(a),len(a)),
          'range':lambda a:max(a)-min(a),'median':lambda a:F(sorted(a)[(len(a)-1)//2]+sorted(a)[len(a)//2],2),
          'sum of squares':lambda a:sum(x*x for x in a),'sum of absolute values':lambda a:sum(abs(x) for x in a),
          'number of distinct values':lambda a:len(set(a))}[k]
        return Expr(ns,lambda m:fun(tuple(m[x] for x in ns)))
    if z:=re.fullmatch(r'absolute difference between ('+V+r') and ('+V+r')',s):
        a,b=z.groups()
        if not {a,b}<=K:raise ValueError('unknown variable')
        return Expr([a,b],lambda m:abs(m[a]-m[b]))
    if z:=re.fullmatch(r'(?:number|count) of (.+?) (?:equal to|equals) ('+N+r')',s):
        ns=varlist(z[1],K);v=number(z[2]);return Expr(ns,lambda m:sum(m[x]==v for x in ns))
    if z:=re.fullmatch(r'('+N+r') times ('+V+r')',s):
        v,k=number(z[1]),z[2]
        if k not in K:raise ValueError('unknown variable')
        return Expr([k],lambda m:v*m[k])
    for t,f in ((' plus ',lambda a,b:a+b),(' minus ',lambda a,b:a-b)):
        if t in s:
            a,b=map(rec,s.rsplit(t,1));return Expr(a.scope|b.scope,lambda m:f(a(m),b(m)))
    raise ValueError('unrecognized arithmetic expression')

def pred(s,K,depth=0):
    if depth>6:raise ValueError('predicate depth')
    rec=lambda x:pred(x,K,depth+1)
    if z:=re.fullmatch(r'if (.+?) then (.+)',s):
        a,b=map(rec,z.groups());return Expr(a.scope|b.scope,lambda m:not a(m) or b(m))
    if z:=re.fullmatch(r'(.+?) if and only if (.+)',s):
        a,b=map(rec,z.groups());return Expr(a.scope|b.scope,lambda m:a(m)==b(m))
    if z:=re.fullmatch(r'either (.+?) or (.+?)(?: but not both)',s):
        a,b=map(rec,z.groups());return Expr(a.scope|b.scope,lambda m:a(m)!=b(m))
    if z:=re.fullmatch(r'either (.+?) or (.+)',s):
        a,b=map(rec,z.groups());return Expr(a.scope|b.scope,lambda m:a(m) or b(m))
    if z:=re.fullmatch(r'both (.+?) and (.+)',s):
        a,b=map(rec,z.groups());return Expr(a.scope|b.scope,lambda m:a(m) and b(m))
    if s.startswith('not (') and s.endswith(')'):
        a=rec(s[5:-1]);return Expr(a.scope,lambda m:not a(m))
    if z:=re.fullmatch(r'(.+) (?:are|must be) (all different|all equal|strictly increasing|strictly decreasing|nondecreasing|nonincreasing|consecutive integers|pairwise coprime)',s):
        ns=varlist(z[1],K);k=z[2]
        if len(ns)<2:raise ValueError('plural constraint')
        from math import gcd
        def test(m):
            a=[m[x] for x in ns]
            return {'all different':lambda:len(set(a))==len(a),'all equal':lambda:len(set(a))==1,
             'strictly increasing':lambda:all(x<y for x,y in zip(a,a[1:])), 'strictly decreasing':lambda:all(x>y for x,y in zip(a,a[1:])),
             'nondecreasing':lambda:all(x<=y for x,y in zip(a,a[1:])), 'nonincreasing':lambda:all(x>=y for x,y in zip(a,a[1:])),
             'consecutive integers':lambda:len(set(a))==len(a) and max(a)-min(a)==len(a)-1,
             'pairwise coprime':lambda:all(gcd(x,y)==1 for i,x in enumerate(a) for y in a[i+1:])}[k]()
        return Expr(ns,test)
    if z:=re.fullmatch(r'('+V+r') is (even|odd|positive|negative|zero|nonnegative|nonpositive)',s):
        k,t=z.groups()
        if k not in K:raise ValueError('unknown variable')
        return Expr([k],lambda m:{'even':m[k]%2==0,'odd':m[k]%2==1,'positive':m[k]>0,'negative':m[k]<0,'zero':m[k]==0,'nonnegative':m[k]>=0,'nonpositive':m[k]<=0}[t])
    if z:=re.fullmatch(r'('+V+r') (?:is divisible by|is a multiple of) ('+N+r')',s):
        k,n=z.groups();d=integer(n)
        if k not in K or d<=0:raise ValueError('invalid divisible predicate')
        return Expr([k],lambda m:m[k]%d==0)
    if z:=re.fullmatch(r'('+V+r') has remainder ('+N+r') modulo ('+N+r')',s):
        k,r,d=z.groups();r,d=integer(r),integer(d)
        if k not in K or not 0<=r<d:raise ValueError('invalid residue')
        return Expr([k],lambda m:m[k]%d==r)
    if z:=re.fullmatch(r'('+V+r') is between ('+N+r') and ('+N+r') inclusive',s):
        k,a,b=z.groups();a,b=number(a),number(b)
        if k not in K or a>b:raise ValueError('invalid interval')
        return Expr([k],lambda m:a<=m[k]<=b)
    if z:=re.fullmatch(r'(exactly|at least|at most) (\d{1,2}) of (.+) equal ('+N+r')',s):
        t,n,group,v=z.groups();ns=varlist(group,K);n=int(n);v=number(v)
        if n>len(ns):raise ValueError('invalid cardinality')
        return Expr(ns,lambda m:cmp(sum(m[k]==v for k in ns),{'exactly':'=','at least':'>=','at most':'<='}[t],n))
    if z:=re.fullmatch(r'the complete (allowed|forbidden) tuples for (.+) are (.+)',s):
        t,group,table=z.groups();ns=varlist(group,K)
        if table in ('none','{}','empty'):rows=()
        else:
            pattern=r'\(([^()]+)\)'
            if not re.fullmatch(pattern+r'(?:\s*,\s*'+pattern+r')*',table):raise ValueError('invalid tuple table')
            rows=tuple(intlist(r,14) for r in re.findall(pattern,table))
        if len(rows)>300 or len(set(rows))!=len(rows) or any(len(r)!=len(ns) for r in rows):raise ValueError('invalid extensional relation')
        allowed=frozenset(rows)
        return Expr(ns,lambda m:(tuple(m[k] for k in ns) in allowed)==(t=='allowed'))
    if z:=re.fullmatch(r'(.+?) ('+REL+r') (.+)',s):
        a,r,b=z.groups();a,b=expression(a,K),expression(b,K)
        return Expr(a.scope|b.scope,lambda m:cmp(a(m),r,b(m)))
    raise ValueError('unrecognized integer constraint')

class CSP:
    def __init__(self,p):
        if not p:raise ValueError('no premises')
        z=re.fullmatch(r'the (?:complete )?finite integer variables are (.+)',p[0])
        if not z:raise ValueError('missing integer variable declaration')
        self.names=distinct_names(z[1],limit=14);K=set(self.names);D={};cs=[]
        for s in p[1:]:
            if z:=re.fullmatch(r'(?:each variable has|all variables have) (?:the )?domain (.+)',s):
                if D:raise ValueError('overlapping domains')
                d=intlist(z[1],24)
                if len(set(d))!=len(d):raise ValueError('duplicate domain value')
                D={k:d for k in self.names};continue
            if z:=re.fullmatch(r'(?:the )?domain of ('+V+r') is all integers from ('+N+r') to ('+N+r') inclusive',s):
                # This alternate representation is parsed before list domains.
                k,a,b=z.groups();a,b=integer(a),integer(b)
                if k not in K or k in D or not 0<=b-a<24:raise ValueError('invalid domain range')
                D[k]=tuple(range(a,b+1));continue
            if z:=re.fullmatch(r'(?:the )?domain of ('+V+r') is (.+)',s):
                k,t=z.groups();d=intlist(t,24)
                if k not in K or k in D or len(set(d))!=len(d):raise ValueError('invalid domain')
                D[k]=d;continue
            cs.append(pred(s,K))
        if set(D)!=K or not all(D.values()) or prod(map(len,D.values()))>250000:raise ValueError('incomplete or oversized finite model')
        if len(cs)>50:raise ValueError('constraint budget')
        self.K=K;self.D=D;self.cs=cs;self.models=[]
        order=sorted(self.names,key=lambda k:(len(D[k]),-sum(k in c.scope for c in cs),k));groups=[[] for _ in order]
        for c in cs:
            if not c.scope:
                if not c({}):return
            else:groups[max(order.index(k) for k in c.scope)].append(c)
        m={}
        def walk(i):
            if i==len(order):
                self.models.append(dict(m));return
            k=order[i]
            for v in sorted(D[k]):
                m[k]=v
                if all(c(m) for c in groups[i]):walk(i+1)
            del m[k]
        walk(0)
        if any(not all(c(m) for c in cs) for m in self.models):raise ValueError('model substitution failed')

def solve(p,q):
    C=CSP(p);M=C.models;K=C.K;n=len(M)
    trace=f'closed integer domains={C.D}; constraints={len(C.cs)}; admissible assignments={n}'
    def ret(rule,v,kind='number'):return op('csp_'+rule,v,trace,kind)
    query=query_body(q)
    if q in ('is the constraint system satisfiable','is there a feasible assignment','does a feasible assignment exist'):return ret('feasible',bool(n),'bool')
    if q=='is the feasible assignment unique':return ret('unique',n==1,'bool')
    if query in ('number of feasible assignments','number of satisfying assignments'):return ret('model_count',n)
    if query=='number of infeasible assignments':return ret('infeasible_count',prod(map(len,C.D.values()))-n)
    if query=='fraction of assignments that are feasible':return ret('feasible_fraction',F(n,prod(map(len,C.D.values()))))
    if not n:return None
    if z:=re.fullmatch(r'(?:how many feasible assignments satisfy|number of feasible assignments satisfying) (.+)',query):
        a=pred(z[1],K);return ret('conditional_count',sum(a(m) for m in M))
    if z:=re.fullmatch(r'probability that (.+) given that (.+) under a uniform feasible assignment',query):
        a,b=map(lambda s:pred(s,K),z.groups());sel=[m for m in M if b(m)]
        return ret('conditional_probability',F(sum(a(m) for m in sel),len(sel)))
    if z:=re.fullmatch(r'probability that (.+) under a uniform feasible assignment',query):
        a=pred(z[1],K);return ret('uniform_marginal_probability',F(sum(a(m) for m in M),n))
    if z:=re.fullmatch(r'(must|can not|can) (.+)',q):
        k,t=z.groups();a=pred(t,K);hits=sum(a(m) for m in M)
        return ret({'must':'entailed','can':'possible','can not':'impossible'}[k],{'must':hits==n,'can':bool(hits),'can not':hits==0}[k],'bool')
    if z:=re.fullmatch(r'(minimum|maximum|expected|mean) feasible value of (.+)',query):
        k,t=z.groups();a=expression(t,K);vals=[a(m) for m in M]
        return ret('minimum_projection' if k=='minimum' else 'maximum_projection' if k=='maximum' else 'mean_projection',min(vals) if k=='minimum' else max(vals) if k=='maximum' else F(sum(vals),n))
    if z:=re.fullmatch(r'(variance|number of possible values|number of impossible domain values|possible values|forced value|most frequent value|frequency of most frequent value) of ('+V+r')',query):
        k,x=z.groups()
        if x not in K:return None
        a=[m[x] for m in M];vals=Counter(a);mean=F(sum(a),n)
        if k=='variance':return ret('marginal_variance',sum((x-mean)**2 for x in a)/n)
        if k=='number of possible values':return ret('support_size',len(vals))
        if k=='number of impossible domain values':return ret('impossible_support_size',len(C.D[x])-len(vals))
        if k=='possible values':return ret('support',tuple(sorted(vals)),'numeric_list')
        if k=='forced value':return ret('forced_value',a[0]) if len(vals)==1 else None
        if k=='frequency of most frequent value':return ret('modal_frequency',max(vals.values()))
        winner=[v for v,c in vals.items() if c==max(vals.values())]
        return ret('mode',winner[0]) if len(winner)==1 else None
    if z:=re.fullmatch(r'(covariance|correlation squared) of ('+V+r') and ('+V+r')',query):
        k,a,b=z.groups()
        if not {a,b}<=K:return None
        x,y=F(sum(m[a] for m in M),n),F(sum(m[b] for m in M),n);cv=sum((m[a]-x)*(m[b]-y) for m in M)/n
        if k=='covariance':return ret('covariance',cv)
        va=sum((m[a]-x)**2 for m in M)/n;vb=sum((m[b]-y)**2 for m in M)/n
        return ret('correlation_squared',cv**2/(va*vb))
    if z:=re.fullmatch(r'(?:are|is) ('+V+r') and ('+V+r') independent under a uniform feasible assignment',q):
        a,b=z.groups()
        if not {a,b}<=K:return None
        A=Counter(m[a] for m in M);B=Counter(m[b] for m in M);AB=Counter((m[a],m[b]) for m in M)
        return ret('marginal_independence',all(AB[x,y]*n==A[x]*B[y] for x,y in product(A,B)),'bool')
    if z:=re.fullmatch(r'(number of distinct feasible tuples|unique feasible tuple|number of forced variables|forced variables)(?: of (.+))?',query):
        mode,group=z.groups();ns=C.names if group is None else varlist(group,K);tuples={tuple(m[x] for x in ns) for m in M};forced=frozenset(k for k in ns if len({m[k] for m in M})==1)
        if mode=='number of distinct feasible tuples':return ret('projection_cardinality',len(tuples))
        if mode=='unique feasible tuple':return ret('unique_projection',next(iter(tuples)),'numeric_list') if len(tuples)==1 else None
        if mode=='forced variables':return ret('forced_variables',forced,'set')
        return ret('forced_variable_count',len(forced))
    if z:=re.fullmatch(r'(minimum|maximum) of (.+)',query):
        mode,t=z.groups();a=expression(t,K);return ret('objective_'+mode,extrema([a(m) for m in M],mode=='maximum'))
    if z:=re.fullmatch(r'number of feasible assignments (minimizing|maximizing) (.+)',query):
        mode,t=z.groups();a=expression(t,K);vs=[a(m) for m in M];v=extrema(vs,mode=='maximizing');return ret('optimal_assignment_count',vs.count(v))
    if z:=re.fullmatch(r'unique feasible tuple (.+) (minimizing|maximizing) (.+)',query):
        group,mode,t=z.groups();ns=varlist(group,K);a=expression(t,K);vs=[a(m) for m in M];v=extrema(vs,mode=='maximizing');tuples={tuple(m[x] for x in ns) for m,w in zip(M,vs) if w==v}
        return ret('optimal_projection',next(iter(tuples)),'numeric_list') if len(tuples)==1 else None
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
