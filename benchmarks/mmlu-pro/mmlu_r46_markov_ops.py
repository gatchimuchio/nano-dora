# SPDX-License-Identifier: Apache-2.0
"""Exact finite Markov chains, path laws, recurrence and reward processes."""
from fractions import Fraction as F
from math import gcd,prod
from collections import deque
from itertools import combinations
import re
from mmlu_r46_reasoning_common import V,N,distinct_names,number,numbers,number_matrix,integer,query_body,op,safe_infer,unique_extreme
from mmlu_r45_matrix_ops import eye,inv,mul,scale,sub,tr,rank,rref,solve_linear,power

def ident(n):return eye(n)
def rowmul(x,A):return mul((tuple(x),),A)[0]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def reachable(A,i):
    got={i};todo=[i]
    for x in todo:
        for y,v in enumerate(A[x]):
            if v and y not in got:got.add(y);todo.append(y)
    return got

def nstep(A,n):
    if not 0<=n<=50:raise ValueError('bounded transition horizon')
    B=eye(len(A))
    while n:
        if n&1:B=mul(B,A)
        n//=2
        if n:A=mul(A,A)
    return B

class Chain:
    def __init__(self,p):
        z=re.fullmatch(r'the complete markov chain has states (.+)',p[0])
        if not z:raise ValueError('complete chain required')
        self.S=distinct_names(z[1],limit=12);self.I={k:i for i,k in enumerate(self.S)};self.n=len(self.S);self.P=None;self.u=None;self.rewards={};rows={}
        for s in p[1:]:
            if z:=re.fullmatch(r'(?:the )?transition matrix is (.+)',s):
                if self.P is not None or rows:raise ValueError('duplicate transition declarations')
                self.P=number_matrix(z[1]);continue
            if z:=re.fullmatch(r'(?:the )?transition probabilities from ('+V+r') in state order are (.+)',s):
                k,t=z.groups()
                if k not in self.I or k in rows or self.P is not None:raise ValueError('duplicate or unknown row')
                rows[k]=numbers(t,12);continue
            if z:=re.fullmatch(r'(?:the )?initial distribution in state order is (.+)',s):
                if self.u is not None:raise ValueError('duplicate initial distribution')
                self.u=numbers(z[1],12);continue
            if z:=re.fullmatch(r'(?:the )?initial state is ('+V+r')',s):
                if self.u is not None:raise ValueError('duplicate initial distribution')
                i=self.I[z[1]];self.u=tuple(F(i==j) for j in range(self.n));continue
            if z:=re.fullmatch(r'(?:state )?reward ('+V+r') in state order is (.+)',s):
                r,t=z.groups()
                if r in self.rewards:raise ValueError('duplicate reward')
                a=numbers(t,12)
                if len(a)!=self.n:raise ValueError('incomplete reward')
                self.rewards[r]=a;continue
            raise ValueError('unrecognized chain premise')
        if self.P is None:
            if set(rows)!=set(self.S):raise ValueError('incomplete transition matrix')
            self.P=tuple(rows[k] for k in self.S)
        if len(self.P)!=self.n or any(len(r)!=self.n or any(x<0 for x in r) or sum(r)!=1 for r in self.P):raise ValueError('nonstochastic transition matrix')
        if self.u is not None and (len(self.u)!=self.n or any(x<0 for x in self.u) or sum(self.u)!=1):raise ValueError('invalid initial distribution')
        self.reach=tuple(reachable(self.P,i) for i in range(self.n));remaining=set(range(self.n));self.classes=[]
        while remaining:
            i=min(remaining);cl={j for j in self.reach[i] if i in self.reach[j]};remaining-=cl;self.classes.append(cl)
        self.closed=[c for c in self.classes if all(self.reach[i]<=c for i in c)];self.rec=set().union(*self.closed);self.trans=set(range(self.n))-self.rec
    def start(self,k=None):
        if k is not None:
            i=self.I[k];return tuple(F(i==j) for j in range(self.n))
        if self.u is None:raise ValueError('initial state unavailable')
        return self.u
    def stationary(self):
        A=tuple(tuple(self.P[j][i]-F(i==j) for j in range(self.n)) for i in range(self.n))+(tuple(F(1) for _ in self.S),);B=tuple((F(0),) for _ in self.S)+((F(1),),)
        t,x,_=solve_linear(A,B)
        if x is None:return None
        pi=tuple(r[0] for r in x)
        if any(v<0 for v in pi) or sum(pi)!=1 or rowmul(pi,self.P)!=pi:raise ValueError('stationary verification failed')
        return pi
    def target(self,t):
        if t=='all absorbing states':return {i for i in range(self.n) if self.P[i][i]==1}
        t=re.sub(r'^(?:the )?states?\s+','',t)
        return {self.I[k] for k in distinct_names(t,limit=12)}
    def hit(self,T):
        if not T:raise ValueError('empty hitting target')
        S=[i for i in range(self.n) if i not in T and self.reach[i]&T];a=[F(i in T) for i in range(self.n)]
        if S:
            Q=tuple(tuple(self.P[i][j] for j in S) for i in S);b=tuple((sum(self.P[i][j] for j in T),) for i in S);M=mul(inv(sub(eye(len(S)),Q)),b)
            for i,r in zip(S,M):a[i]=r[0]
        if any(not 0<=x<=1 for x in a) or any(a[i]!=dot(self.P[i],a) for i in range(self.n) if i not in T):raise ValueError('hitting equation failed')
        return tuple(a)
    def hit_time(self,T):
        h=self.hit(T);S=[i for i in range(self.n) if i not in T and h[i]==1];a=[F(0) if i in T else None for i in range(self.n)]
        if S:
            Q=tuple(tuple(self.P[i][j] for j in S) for i in S);b=tuple((F(1),) for _ in S);M=mul(inv(sub(eye(len(S)),Q)),b)
            for i,r in zip(S,M):a[i]=r[0]
        if any(a[i] is not None and a[i]!=1+sum(self.P[i][j]*a[j] for j in range(self.n) if self.P[i][j]) for i in S):raise ValueError('hitting time equation failed')
        return tuple(a)
    def survival(self,T,u,n):
        if not 0<=n<=60 or not T:raise ValueError('bounded hitting horizon')
        v=tuple(x if i not in T else F(0) for i,x in enumerate(u))
        for _ in range(n):v=tuple(x if i not in T else F(0) for i,x in enumerate(rowmul(v,self.P)))
        return sum(v)
    def period(self,i):
        cl=next(c for c in self.classes if i in c);d={i:0};todo=[i]
        for x in todo:
            for y in cl:
                if self.P[x][y] and y not in d:d[y]=d[x]+1;todo.append(y)
        g=0
        for x in cl:
            for y in cl:
                if self.P[x][y]:g=gcd(g,abs(d[x]+1-d[y]))
        if not g:raise ValueError('no positive-length return')
        return g
    def occupation(self,u,n):
        if not 0<=n<=100:raise ValueError('occupation horizon')
        a=[F(0) for _ in self.S];v=u
        for _ in range(n):
            a=[x+y for x,y in zip(a,v)];v=rowmul(v,self.P)
        if sum(a)!=n:raise ValueError('occupation check')
        return tuple(a)

def solve(p,q):
    c=Chain(p);P=c.P;S=c.S;I=c.I;n=c.n;query=query_body(q);trace=f'complete stochastic rows={P}; states={S}; classes={c.classes}; initial={c.u}'
    def ret(k,v,kind='number'):return op('markov_'+k,v,trace,kind)
    if z:=re.fullmatch(r'(?:the )?(?:one-step )?transition probability from ('+V+r') to ('+V+r')',query):
        a,b=z.groups();return ret('one_step',P[I[a]][I[b]])
    if z:=re.fullmatch(r'(\d{1,2})-step transition probability from ('+V+r') to ('+V+r')',query):
        m,a,b=z.groups();return ret('nstep',nstep(P,int(m))[I[a]][I[b]])
    if z:=re.fullmatch(r'(\d{1,2})-step transition matrix',query):return ret('transition_power',nstep(P,int(z[1])),'matrix')
    if z:=re.fullmatch(r'(?:the )?distribution after (\d{1,2}) steps(?: from ('+V+r'))?',query):
        m,a=z.groups();return ret('transient_distribution',rowmul(c.start(a),nstep(P,int(m))),'numeric_list')
    if z:=re.fullmatch(r'probability of being in (.+?) after (\d{1,2}) steps(?: from ('+V+r'))?',query):
        t,m,a=z.groups();u=rowmul(c.start(a),nstep(P,int(m)));return ret('transient_event_probability',sum(u[i] for i in c.target(t)))
    if z:=re.fullmatch(r'probability of path (.+?)(?: given start)?',query):
        ns=tuple(x.strip() for x in z[1].split(','));ids=tuple(I[x] for x in ns)
        if not 1<=len(ids)<=60:return None
        v=prod(P[a][b] for a,b in zip(ids,ids[1:]))
        if not query.endswith(' given start'):v*=c.start()[ids[0]]
        return ret('path_conditional' if query.endswith(' given start') else 'path_joint',v)
    if z:=re.fullmatch(r'(probability of ever hitting|probability of eventually reaching|expected time to first hit) (.+?)(?: from ('+V+r'))?',query):
        t,group,a=z.groups();T=c.target(group);u=c.start(a)
        h=c.hit_time(T) if t.startswith('expected') else c.hit(T)
        if any(u[i] and h[i] is None for i in range(n)):return None
        return ret('mean_hitting_time' if t.startswith('expected') else 'hitting_probability',sum(u[i]*h[i] for i in range(n) if u[i]))
    if z:=re.fullmatch(r'probability of first hitting (.+?) (within|at exactly|after more than) (\d{1,2}) steps(?: from ('+V+r'))?',query):
        t,k,m,a=z.groups();m=int(m);T=c.target(t);u=c.start(a);v=c.survival(T,u,m)
        if k=='within':return ret('hitting_cdf',1-v)
        if k=='after more than':return ret('hitting_survival',v)
        return ret('first_passage_mass',(1 if not m else c.survival(T,u,m-1))-v)
    if z:=re.fullmatch(r'expected return time to ('+V+r')',query):
        i=I[z[1]];h=c.hit_time({i})
        if any(P[i][j] and h[j] is None for j in range(n)):return None
        return ret('mean_return_time',1+sum(P[i][j]*h[j] for j in range(n) if P[i][j]))
    if z:=re.fullmatch(r'probability of ever returning to ('+V+r')',query):
        i=I[z[1]];return ret('return_probability',dot(P[i],c.hit({i})))
    if query in ('stationary distribution','number of stationary distributions','number of closed communicating classes','number of communicating classes','number of transient states','number of recurrent states','number of absorbing states','number of nonabsorbing states','transient states','recurrent states','absorbing states','number of free parameters in the stationary distribution'):
        if query=='stationary distribution':
            pi=c.stationary();return ret('stationary_distribution',pi,'numeric_list') if pi is not None else None
        if query=='number of stationary distributions':return ret('unique_stationary_count',1) if len(c.closed)==1 else None
        absorb={i for i in range(n) if P[i][i]==1};d={'number of closed communicating classes':len(c.closed),'number of communicating classes':len(c.classes),'number of transient states':len(c.trans),'number of recurrent states':len(c.rec),'number of absorbing states':len(absorb),'number of nonabsorbing states':n-len(absorb),'transient states':frozenset(S[i] for i in c.trans),'recurrent states':frozenset(S[i] for i in c.rec),'absorbing states':frozenset(S[i] for i in absorb),'number of free parameters in the stationary distribution':len(c.closed)-1}
        v=d[query];return ret(query.replace(' ','_'),v,'set' if isinstance(v,frozenset) else 'number')
    if z:=re.fullmatch(r'stationary probability of (.+)',query):
        pi=c.stationary();return ret('stationary_event_mass',sum(pi[i] for i in c.target(z[1]))) if pi is not None else None
    if z:=re.fullmatch(r'(?:the )?period of ('+V+r')',query):return ret('period',c.period(I[z[1]]))
    if z:=re.fullmatch(r'communicating class of ('+V+r')',query):
        i=I[z[1]];return ret('communicating_class',frozenset(S[j] for j in next(x for x in c.classes if i in x)),'set')
    if z:=re.fullmatch(r'is ('+V+r') (absorbing|recurrent|transient|aperiodic)',q):
        a,t=z.groups();i=I[a];v={'absorbing':lambda:P[i][i]==1,'recurrent':lambda:i in c.rec,'transient':lambda:i in c.trans,'aperiodic':lambda:c.period(i)==1}[t]()
        return ret('state_'+t,v,'bool')
    if z:=re.fullmatch(r'do ('+V+r') and ('+V+r') communicate',q):
        a,b=map(I.__getitem__,z.groups());return ret('communication',b in c.reach[a] and a in c.reach[b],'bool')
    if q in ('is the chain irreducible','is the chain aperiodic','is the chain ergodic','is the chain absorbing','does the chain have a unique stationary distribution'):
        k=q.removeprefix('is the chain ');irreducible=len(c.classes)==1
        d={'irreducible':lambda:irreducible,'aperiodic':lambda:all(c.period(i)==1 for i in range(n)),'ergodic':lambda:irreducible and c.period(0)==1,'absorbing':lambda:all(len(x)==1 and P[next(iter(x))][next(iter(x))]==1 for x in c.closed),'does the chain have a unique stationary distribution':lambda:len(c.closed)==1}
        return ret(k.replace(' ','_'),d[k](),'bool')
    if z:=re.fullmatch(r'expected number of visits to (.+?) during the first (\d{1,2}) states(?: from ('+V+r'))?',query):
        t,m,a=z.groups();v=c.occupation(c.start(a),int(m));return ret('finite_occupation',sum(v[i] for i in c.target(t)))
    if z:=re.fullmatch(r'expected total reward ('+V+r') during the first (\d{1,2}) states(?: from ('+V+r'))?',query):
        k,m,a=z.groups();return ret('finite_reward',dot(c.occupation(c.start(a),int(m)),c.rewards[k]))
    if z:=re.fullmatch(r'expected reward ('+V+r') after (\d{1,2}) steps(?: from ('+V+r'))?',query):
        k,m,a=z.groups();return ret('point_reward',dot(rowmul(c.start(a),nstep(P,int(m))),c.rewards[k]))
    if z:=re.fullmatch(r'expected discounted total reward ('+V+r') with discount ('+N+r')(?: from ('+V+r'))?',query):
        k,g,a=z.groups();g=number(g)
        if not 0<=g<1:return None
        r=c.rewards[k];v=tuple(x[0] for x in mul(inv(sub(eye(n),scale(P,g))),tuple((x,) for x in r)))
        if any(v[i]!=r[i]+g*dot(P[i],v) for i in range(n)):return None
        return ret('discounted_reward',dot(c.start(a),v))
    if z:=re.fullmatch(r'long-run expected reward ('+V+r') under the stationary distribution',query):
        pi=c.stationary();return ret('stationary_reward',dot(pi,c.rewards[z[1]])) if pi is not None else None
    if z:=re.fullmatch(r'total variation distance from stationarity after (\d{1,2}) steps(?: from ('+V+r'))?',query):
        m,a=z.groups();pi=c.stationary();u=rowmul(c.start(a),nstep(P,int(m)))
        return ret('total_variation_to_stationarity',sum(abs(x-y) for x,y in zip(pi,u))/2) if pi is not None else None
    if z:=re.fullmatch(r'(?:the )?fundamental matrix of transient states',query):
        T=sorted(c.trans)
        if not T:return None
        return ret('fundamental_matrix',inv(sub(eye(len(T)),tuple(tuple(P[i][j] for j in T) for i in T))),'matrix')
    if z:=re.fullmatch(r'expected total visits to transient state ('+V+r')(?: from ('+V+r'))?',query):
        t,a=z.groups();T=sorted(c.trans);j=I[t]
        if j not in T:return None
        Fm=inv(sub(eye(len(T)),tuple(tuple(P[i][k] for k in T) for i in T)));u=c.start(a)
        return ret('total_transient_visits',sum(u[i]*Fm[h][T.index(j)] for h,i in enumerate(T)))
    if z:=re.fullmatch(r'probability of eventual absorption in ('+V+r')(?: from ('+V+r'))?',query):
        t,a=z.groups();i=I[t]
        if P[i][i]!=1:return None
        return ret('absorption_probability',dot(c.start(a),c.hit({i})))
    if z:=re.fullmatch(r'expected time to absorption(?: from ('+V+r'))?',query):
        T={i for i in range(n) if P[i][i]==1};u=c.start(z[1]);h=c.hit_time(T)
        return ret('absorption_time',sum(u[i]*h[i] for i in range(n) if u[i])) if all(not u[i] or h[i] is not None for i in range(n)) else None
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
