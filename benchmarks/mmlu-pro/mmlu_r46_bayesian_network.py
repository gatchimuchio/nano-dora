# SPDX-License-Identifier: Apache-2.0
"""Complete binary Bayesian networks and explicit causal interventions.

Exact factorized enumeration uses the declared DAG and every CPT entry, with
false-first parent ordering. Observational conditioning does not replace a
mechanism. Interventions use truncated factorization only if the model is
explicitly causal. Structural d-separation uses ancestral moralization.
"""
from fractions import Fraction as F
from itertools import product,combinations
from collections import defaultdict
from math import prod
import re
from mmlu_r46_reasoning_common import V,N,distinct_names,number,numbers,query_body,op,safe_infer,unique_extreme

class Network:
    def __init__(self,p):
        z=re.fullmatch(r'the complete binary (causal )?bayesian network has variables (.+)',p[0])
        if not z:raise ValueError('network declaration required')
        self.causal=bool(z[1]);self.K=distinct_names(z[2],limit=14);self.D={};self.C={}
        for s in p[1:]:
            if z:=re.fullmatch(r'node ('+V+r') has no parents and probability ('+N+r') of being true',s):
                k,t=z.groups();ps=();a=(number(t),)
            elif z:=re.fullmatch(r'node ('+V+r') has parents (.+?) and true probabilities (.+) in false-first parent-state order',s):
                k,g,t=z.groups();ps=distinct_names(g,limit=7);a=numbers(t,120)
            else:raise ValueError('unrecognized complete CPT')
            if k not in self.K or k in self.D or k in ps or not set(ps)<=set(self.K) or len(a)!=2**len(ps) or any(not 0<=v<=1 for v in a):raise ValueError('invalid CPT or parent list')
            self.D[k]=ps;self.C[k]=dict(zip(product((False,True),repeat=len(ps)),a))
        if set(self.D)!=set(self.K):raise ValueError('CPT incomplete')
        self.children={k:set() for k in self.K}
        for k,ps in self.D.items():
            for a in ps:self.children[a].add(k)
        self.order=[];left=set(self.K)
        while left:
            eligible=sorted(k for k in left if set(self.D[k])<=set(self.order))
            if not eligible:raise ValueError('cyclic Bayesian network')
            self.order.extend(eligible);left-=set(eligible)
        self._cache={}
    def assignments(self,t):
        # Explicit truth assignments; every comma/conjunction is interpreted
        # as a separate literal, with conflicting repeated literals rejected.
        t=re.sub(r'\s+and\s+',',',t);out={}
        for s in t.split(','):
            p=s.strip()
            if z:=re.fullmatch(r'('+V+r') (?:is|equals) (true|false)',p):k,v=z[1],z[2]=='true'
            elif z:=re.fullmatch(r'('+V+r')\s*=\s*(true|false|1|0)',p):k,v=z[1],z[2] in ('true','1')
            elif z:=re.fullmatch(r'not ('+V+r')',p):k,v=z[1],False
            elif re.fullmatch(V,p):k,v=p,True
            else:raise ValueError('not an explicit truth assignment')
            if k not in self.K or k in out:raise ValueError('invalid or repeated literal')
            out[k]=v
        if not out:raise ValueError('empty assignment')
        return out
    def law(self,do=None):
        do=do or {};key=tuple(sorted(do.items()))
        if key in self._cache:return self._cache[key]
        if do and not self.causal:raise ValueError('no causal permission in network semantics')
        if not set(do)<=set(self.K):raise ValueError('unknown intervention')
        rows=[];m={}
        def walk(i,w):
            if i==len(self.order):rows.append((dict(m),w));return
            k=self.order[i]
            if k in do:
                m[k]=do[k];walk(i+1,w);del m[k];return
            p=self.C[k][tuple(m[a] for a in self.D[k])]
            for v,x in ((False,1-p),(True,p)):
                if x:m[k]=v;walk(i+1,w*x)
            if k in m:del m[k]
        walk(0,F(1))
        if sum(v for m,v in rows)!=1:raise ValueError('factorization failed normalization')
        self._cache[key]=rows;return rows
    def condition(self,ev=None,do=None):
        ev=ev or {};rows=[(m,w) for m,w in self.law(do) if all(m[k]==v for k,v in ev.items())];z=sum(w for m,w in rows)
        if not z:raise ValueError('zero mass evidence')
        return [(m,w/z) for m,w in rows]
    def mass(self,assignment,ev=None,do=None):
        return sum((w for m,w in self.condition(ev,do) if all(m[k]==v for k,v in assignment.items())),F(0))
    def ancestors(self,s):
        a=set(s);todo=list(s)
        for k in todo:
            for x in self.D[k]:
                if x not in a:a.add(x);todo.append(x)
        return a
    def descendants(self,s):
        a=set(s);todo=list(s)
        for k in todo:
            for x in self.children[k]:
                if x not in a:a.add(x);todo.append(x)
        return a
    def dsep(self,X,Y,Z):
        if (X&Y or X&Z or Y&Z) or not X or not Y:raise ValueError('disjoint d-separation sets required')
        A=self.ancestors(X|Y|Z);adj={k:set() for k in A}
        for k in A:
            for a in self.D[k]:adj[k].add(a);adj[a].add(k)
            for a,b in combinations(self.D[k],2):adj[a].add(b);adj[b].add(a)
        got=set(X);todo=list(X)
        for k in todo:
            for a in adj[k]-Z-got:got.add(a);todo.append(a)
        return not bool(got&Y)

def solve(p,q):
    B=Network(p);query=query_body(q);K=set(B.K)
    trace=f'complete binary DAG parents={B.D}; CPT={B.C}; causal={B.causal}'
    def ret(k,v,kind='number'):return op('bayesnet_'+k,v,trace,kind)
    def keys(t):
        a=set(distinct_names(t,empty=True,limit=14))
        if not a<=K:raise ValueError('unknown variable')
        return a
    def conditions(t):
        do=None;ev=None
        if ' under intervention ' in t:t,d=t.split(' under intervention ',1);do=B.assignments(d)
        if ' given ' in t:t,e=t.split(' given ',1);ev=B.assignments(e)
        return t,ev,do
    if not query.startswith('probability of the most probable truth tuple') and (z:=re.fullmatch(r'probability (?:that|of) (.+)',query)):
        t,ev,do=conditions(z[1]);a=B.assignments(t)
        return ret('interventional_event' if do else 'posterior_event' if ev else 'joint_event',B.mass(a,ev,do))
    if z:=re.fullmatch(r'odds that (.+)',query):
        t,ev,do=conditions(z[1]);a=B.assignments(t);v=B.mass(a,ev,do)
        return ret('posterior_odds' if ev else 'interventional_odds' if do else 'marginal_odds',v/(1-v),'ratio')
    if z:=re.fullmatch(r'(expected number|variance of the number|probability all|probability none|probability at least (\d{1,2})|probability exactly (\d{1,2})) (?:of )?(.+?) (?:are|being) true(?: given (.+))?',query):
        mode,at,exact,t,e=z.groups();ks=keys(t);ev=B.assignments(e) if e else None
        if not ks:return None
        rows=B.condition(ev);dist=defaultdict(F)
        for m,w in rows:dist[sum(m[k] for k in ks)]+=w
        mean=sum(v*w for v,w in dist.items())
        if mode=='expected number':return ret('expected_true_count',mean)
        if mode=='variance of the number':return ret('true_count_variance',sum(w*(v-mean)**2 for v,w in dist.items()))
        if mode=='probability all':return ret('all_true',dist[len(ks)])
        if mode=='probability none':return ret('none_true',dist[0])
        if at is not None:return ret('true_count_tail',sum(w for i,w in dist.items() if i>=int(at)))
        return ret('true_count_exact',dist[int(exact)])
    if z:=re.fullmatch(r'(most probable truth tuple|probability of the most probable truth tuple|number of positive-probability truth tuples|collision probability of truth tuples) (?:of|for) (.+)',query):
        mode,t=z.groups();t,ev,do=conditions(t);ns=B.K if t=='all variables' else distinct_names(t,limit=14)
        if not set(ns)<=K:return None
        d=defaultdict(F)
        for m,w in B.condition(ev,do):d[tuple(int(m[k]) for k in ns)]+=w
        if mode=='most probable truth tuple':return ret('map_assignment',unique_extreme(d,True),'numeric_list')
        if mode.startswith('probability'):return ret('map_mass',max(d.values()))
        if mode.startswith('number'):return ret('support_count',len(d))
        return ret('collision_probability',sum(v*v for v in d.values()))
    if z:=re.fullmatch(r'(?:are|is) (.+?) and (.+?) (d-separated|conditionally independent|independent)(?: given (.+))?',q):
        a,b,mode,e=z.groups();X,Y=keys(a),keys(b)
        if X&Y or not X or not Y:return None
        if mode=='d-separated':return ret('d_separation',B.dsep(X,Y,keys(e) if e else set()),'bool')
        # Full conditional independence is quantified over all assignments to
        # the conditioning variables, not just a single observed stratum.
        if mode=='conditionally independent' and e is None:return None
        Z=keys(e) if e else set()
        if X&Z or Y&Z:return None
        groups=defaultdict(list);x=tuple(sorted(X));y=tuple(sorted(Y));z=tuple(sorted(Z))
        for m,w in B.law():groups[tuple(m[k] for k in z)].append((m,w))
        for rows in groups.values():
            px=defaultdict(F);py=defaultdict(F);pxy=defaultdict(F);total=sum(w for m,w in rows)
            for m,w in rows:
                a,b=tuple(m[k] for k in x),tuple(m[k] for k in y);px[a]+=w;py[b]+=w;pxy[a,b]+=w
            if any(pxy[a,b]*total!=px[a]*py[b] for a,b in product(px,py)):
                return ret('conditional_independence' if Z else 'independence',False,'bool')
        return ret('conditional_independence' if Z else 'independence',True,'bool')
    if z:=re.fullmatch(r'(covariance|correlation squared) of ('+V+r') and ('+V+r')(?: given (.+))?',query):
        mode,a,b,e=z.groups();rows=B.condition(B.assignments(e) if e else None);x=sum(w*m[a] for m,w in rows);y=sum(w*m[b] for m,w in rows);cov=sum(w*(m[a]-x)*(m[b]-y) for m,w in rows)
        return ret('binary_covariance',cov) if mode=='covariance' else ret('binary_correlation_squared',cov**2/(x*(1-x)*y*(1-y)))
    if z:=re.fullmatch(r'(parents|children|ancestors|descendants|markov blanket) of ('+V+r')',query):
        t,k=z.groups();ps=set(B.D[k]);ch=B.children[k]
        d={'parents':lambda:ps,'children':lambda:ch,'ancestors':lambda:B.ancestors({k})-{k},'descendants':lambda:B.descendants({k})-{k},'markov blanket':lambda:(ps|ch|{a for x in ch for a in B.D[x]})-{k}}
        return ret(t.replace(' ','_'),frozenset(d[t]()),'set')
    if query in ('number of root variables','number of leaf variables','number of directed edges','number of complete true-false cpt probability entries','number of stated true-probability entries','number of free bernoulli parameters','number of variables'):
        d={'number of root variables':sum(not ps for ps in B.D.values()),'number of leaf variables':sum(not ps for ps in B.children.values()),'number of directed edges':sum(map(len,B.D.values())),
           'number of complete true-false cpt probability entries':sum(2*len(a) for a in B.C.values()),'number of stated true-probability entries':sum(len(a) for a in B.C.values()),'number of free bernoulli parameters':sum(len(a) for a in B.C.values()),'number of variables':len(B.K)}
        return ret(query.replace(' ','_'),d[query])
    if z:=re.fullmatch(r'(average causal effect|causal risk ratio|causal odds ratio|observational risk difference|observational risk ratio|confounding bias in the risk difference) of ('+V+r') on ('+V+r')',query):
        t,x,y=z.groups()
        if x==y or not {x,y}<=K or (not B.causal and t.startswith(('average causal','causal','confounding'))):return None
        a={y:True};obs=lambda v:B.mass(a,{x:v});causal=lambda v:B.mass(a,do={x:v})
        if t.startswith('observational'):
            p1,p0=obs(True),obs(False);v=p1-p0 if t.endswith('difference') else p1/p0
        else:
            p1,p0=causal(True),causal(False)
            if t=='average causal effect':v=p1-p0
            elif t=='causal risk ratio':v=p1/p0
            elif t=='causal odds ratio':v=p1*(1-p0)/(p0*(1-p1))
            else:v=(obs(True)-obs(False))-(p1-p0)
        return ret(t.replace(' ','_'),v)
    if z:=re.fullmatch(r'posterior probability of (.+?) after observing (.+)',query):
        a,e=map(B.assignments,z.groups());return ret('posterior_event',B.mass(a,e))
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
