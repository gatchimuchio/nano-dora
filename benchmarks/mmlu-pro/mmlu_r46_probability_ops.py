# SPDX-License-Identifier: Apache-2.0
"""Finite probability spaces, composed events, conditional random variables,
Bayesian evidence and exact decision analysis over a closed outcome inventory.
"""
from fractions import Fraction as F
from itertools import combinations,product
from collections import defaultdict
from math import prod
import re
from mmlu_r46_reasoning_common import V,N,distinct_names,number,numbers,query_body,op,safe_infer,unique_extreme,extrema
from mmlu_r46_constraint_ops import expression,pred

class Space:
    def __init__(self,p):
        z=re.fullmatch(r'the complete sample space (?:is|has outcomes) (.+)',p[0])
        if not z:raise ValueError('closed sample space required')
        self.S=distinct_names(z[1],limit=36);self.U=frozenset(self.S);self.P={};self.E={};self.R={};self.A={}
        for s in p[1:]:
            if z:=re.fullmatch(r'outcome ('+V+r') has probability ('+N+r')',s):
                k,v=z.groups();v=number(v)
                if k not in self.U or k in self.P:raise ValueError('unknown or repeated outcome')
                self.P[k]=v;continue
            if z:=re.fullmatch(r'the probabilities in sample-space order are (.+)',s):
                if self.P:raise ValueError('probabilities already declared')
                v=numbers(z[1],36)
                if len(v)!=len(self.S):raise ValueError('incomplete distribution')
                self.P=dict(zip(self.S,v));continue
            if s=='all outcomes are equally likely':
                if self.P:raise ValueError('probabilities already declared')
                self.P={k:F(1,len(self.S)) for k in self.S};continue
            if z:=re.fullmatch(r'event ('+V+r') (?:is|contains|consists of) (.+)',s):
                k,t=z.groups();a=frozenset(distinct_names(t,empty=True,limit=36))
                if k in self.E or k in self.R or k in self.A or not a<=self.U:raise ValueError('invalid event')
                self.E[k]=a;continue
            if z:=re.fullmatch(r'(random variable|action) ('+V+r') has (?:values|payoffs) (.+) in sample-space order',s):
                kind,k,t=z.groups();v=numbers(t,36)
                if any(k in d for d in (self.E,self.R,self.A)) or len(v)!=len(self.S):raise ValueError('incomplete or repeated value declaration')
                (self.R if kind=='random variable' else self.A)[k]=dict(zip(self.S,v));continue
            raise ValueError('unrecognized probability premise')
        if set(self.P)!=self.U or any(x<0 for x in self.P.values()) or sum(self.P.values())!=1:raise ValueError('not a complete probability distribution')
    def event(self,s,depth=0):
        if depth>8:raise ValueError('event depth')
        if s in self.E:return self.E[s]
        if s=='certain event':return self.U
        if s=='impossible event':return frozenset()
        if s.startswith('outcome ') and s[8:] in self.U:return frozenset([s[8:]])
        if s.startswith('not '):
            t=s[4:]
            if not (t.startswith('(') and t.endswith(')')) and any(x in t for x in (' and ',' or ',' without ')):raise ValueError('ambiguous complement')
            return self.U-self.event(t,depth+1)
        if s.startswith('(') and s.endswith(')') and s.count('(')==s.count(')')==1:return self.event(s[1:-1],depth+1)
        # Without explicit grouping, mixed connectives are ambiguous.
        for token,fn in ((' or but not both ',lambda a,b:a^b),(' and ',lambda a,b:a&b),(' or ',lambda a,b:a|b),(' without ',lambda a,b:a-b)):
            if token in s:
                if s.count(token)!=1 or any(t in s for t in (' and ',' or ',' without ') if t!=token and t not in token):raise ValueError('ambiguous compound event')
                a,b=s.split(token);return fn(self.event(a,depth+1),self.event(b,depth+1))
        # A numerical event is evaluated from the random-variable row, not from
        # event labels or choice text. Predicates using parity require integers.
        if self.R:
            a=pred(s,set(self.R))
            if any(t in s for t in (' even',' odd',' modulo ',' divisible ','multiple of','coprime','consecutive integers')) and any(self.R[k][o].denominator!=1 for k in a.scope for o in self.S):raise ValueError('integer-only predicate')
            return frozenset(o for o in self.S if a({k:v[o] for k,v in self.R.items()}))
        raise ValueError('unknown event')
    def prob(self,s):return sum((self.P[k] for k in s),F(0))
    def weights(self,s):
        z=self.prob(s)
        if not z:raise ValueError('zero probability conditioning')
        return {k:self.P[k]/z for k in s if self.P[k]}
    def rv(self,t):
        if t in self.R:return self.R[t]
        if t in self.A:return self.A[t]
        if t.startswith('indicator of '):
            a=self.event(t[13:]);return {k:F(k in a) for k in self.S}
        a=expression(t,set(self.R));return {k:a({x:r[k] for x,r in self.R.items()}) for k in self.S}
    def moments(self,x,w):
        m=sum(x[k]*v for k,v in w.items());var=sum((x[k]-m)**2*v for k,v in w.items());return m,var
    def law(self,x,w):
        vals=defaultdict(F)
        for k,p in w.items():vals[x[k]]+=p
        return dict(vals)
    def partition(self,ns):
        events=[self.event(k) for k in ns]
        if set().union(*events)!=self.U or any(a&b for a,b in combinations(events,2)):raise ValueError('not a partition')
        return events

def solve(p,q):
    s=Space(p);U=s.U;P=s.P;E=s.E;A=s.A;query=query_body(q)
    trace=f'complete outcomes={s.S}; probabilities={P}; events={sorted(E)}; variables={sorted(s.R)}; actions={sorted(A)}'
    def ret(k,v,kind='number'):return op('probability_'+k,v,trace,kind)
    if z:=re.fullmatch(r'probability of (.+?) given (?:that )?(.+)',query):
        a,b=map(s.event,z.groups());return ret('conditional',s.prob(a&b)/s.prob(b))
    if not query.startswith(('probability of a value ', 'probability of loss of action ', 'probability of being optimal of action ')) and (z:=re.fullmatch(r'(?:probability of|chance of) (.+)',query)):return ret('event_mass',s.prob(s.event(z[1])))
    if z:=re.fullmatch(r'odds in favor of (.+)',query):
        pa=s.prob(s.event(z[1]));return ret('odds',pa/(1-pa),'ratio')
    if z:=re.fullmatch(r'odds against (.+)',query):
        pa=s.prob(s.event(z[1]));return ret('odds_against',(1-pa)/pa,'ratio')
    if z:=re.fullmatch(r'(positive likelihood ratio|negative likelihood ratio|sensitivity|specificity|positive predictive value|negative predictive value|false positive rate|false negative rate|accuracy|balanced accuracy|f1 score) of test (.+?) for condition (.+)',query):
        mode,t,c=z.groups();a,b=s.event(t),s.event(c);tp=s.prob(a&b);fp=s.prob(a-b);fn=s.prob(b-a);tn=s.prob(U-(a|b))
        f={'positive likelihood ratio':lambda:(tp/(tp+fn))/(fp/(fp+tn)),'negative likelihood ratio':lambda:(fn/(tp+fn))/(tn/(tn+fp)),
           'sensitivity':lambda:tp/(tp+fn),'specificity':lambda:tn/(tn+fp),'positive predictive value':lambda:tp/(tp+fp),
           'negative predictive value':lambda:tn/(tn+fn),'false positive rate':lambda:fp/(fp+tn),'false negative rate':lambda:fn/(fn+tp),
           'accuracy':lambda:tp+tn,'balanced accuracy':lambda:(tp/(tp+fn)+tn/(tn+fp))/2,'f1 score':lambda:2*tp/(2*tp+fp+fn)}
        return ret('diagnostic_'+mode.replace(' ','_'),f[mode]())
    if not q.startswith(('are events ','are random variables ')) and (z:=re.fullmatch(r'(?:are|is) (.+?) and (.+?) (independent|mutually exclusive|equally likely)',q)):
        a,b,t=z.groups();a,b=s.event(a),s.event(b);pa,pb,pab=s.prob(a),s.prob(b),s.prob(a&b)
        return ret('event_'+t.replace(' ','_'),{'independent':pab==pa*pb,'mutually exclusive':not bool(a&b),'equally likely':pa==pb}[t],'bool')
    if z:=re.fullmatch(r'does (.+) imply (.+)',q):
        a,b=map(s.event,z.groups());return ret('set_implication',a<=b,'bool')
    if z:=re.fullmatch(r'are events (.+) (a partition|mutually exclusive|exhaustive|pairwise independent|mutually independent)',q):
        t,k=z.groups();ns=distinct_names(t,limit=12);a=[s.event(x) for x in ns]
        if len(a)<2 or k=='mutually independent' and len(a)>10:return None
        disj=all(not x&y for x,y in combinations(a,2));exh=set().union(*a)==U
        def ind(levels):return all(s.prob(frozenset.intersection(*g))==prod(s.prob(x) for x in g) for n in levels for g in combinations(a,n))
        v={'a partition':lambda:disj and exh,'mutually exclusive':lambda:disj,'exhaustive':lambda:exh,'pairwise independent':lambda:ind([2]),'mutually independent':lambda:ind(range(2,len(a)+1))}[k]()
        return ret(k.replace(' ','_'),v,'bool')
    if z:=re.fullmatch(r'(number of outcomes in|number of positive-probability outcomes in) (.+)',query):
        k,t=z.groups();a=s.event(t);return ret('event_cardinality' if k.startswith('number of outcomes') else 'positive_mass_cardinality',len(a) if k.startswith('number of outcomes') else sum(P[x]>0 for x in a))
    if z:=re.fullmatch(r'outcomes in (.+)',query):return ret('event_support',s.event(z[1]),'set')
    if z:=re.fullmatch(r'(?:posterior odds ratio|bayes factor) for (.+?) versus (.+?) given (.+)',query):
        a,b,e=map(s.event,z.groups());pa,pb=s.prob(a),s.prob(b);a1,b1=s.prob(a&e),s.prob(b&e)
        if a&b or not pa or not pb:return None
        return ret('bayes_factor' if query.startswith('bayes') else 'posterior_odds_ratio',a1*pb/(b1*pa) if query.startswith('bayes') else a1/b1,'ratio')
    if z:=re.fullmatch(r'(covariance|correlation squared) of (.+?) and (.+?)(?: given (.+))?',query):
        k,a,b,c=z.groups();x,y=s.rv(a),s.rv(b);w=s.weights(s.event(c) if c else U);mx,vx=s.moments(x,w);my,vy=s.moments(y,w);cv=sum(w[o]*(x[o]-mx)*(y[o]-my) for o in w)
        return ret(k.replace(' ','_'),cv if k=='covariance' else cv**2/(vx*vy))
    if z:=re.fullmatch(r'are random variables ('+V+r') and ('+V+r') independent',q):
        a,b=z.groups();x,y=s.R[a],s.R[b];w=s.weights(U);px,py=s.law(x,w),s.law(y,w);joint=defaultdict(F)
        for o,v in w.items():joint[x[o],y[o]]+=v
        return ret('random_variable_independence',all(joint[i,j]==px[i]*py[j] for i,j in product(px,py)),'bool')
    if not query.startswith(('expected value of perfect information','expected value of information from','variance of conditional expectation of')) and (z:=re.fullmatch(r'(expected value|mean|variance|second moment|third moment|third central moment|fourth central moment|expected absolute deviation from the mean|minimum possible value|maximum possible value|support size|mode|median|probability of a value above the mean|probability of a value below the mean|coefficient of variation squared|collision probability) of (.+?)(?: given (.+))?',query)):
        k,t,c=z.groups();x=s.rv(t);w=s.weights(s.event(c) if c else U);law=s.law(x,w);m,v=s.moments(x,w)
        if k=='mode':return ret('mode',unique_extreme(law,True))
        if k=='median':
            ordered=sorted(law);lo=next(a for a in ordered if sum(p for x,p in law.items() if x<=a)>=F(1,2));hi=next(a for a in ordered[::-1] if sum(p for x,p in law.items() if x>=a)>=F(1,2))
            if lo!=hi:return None
            return ret('median',lo)
        f={'expected value':lambda:m,'mean':lambda:m,'variance':lambda:v,'second moment':lambda:sum(w[o]*x[o]**2 for o in w),'third moment':lambda:sum(w[o]*x[o]**3 for o in w),
            'third central moment':lambda:sum(w[o]*(x[o]-m)**3 for o in w),'fourth central moment':lambda:sum(w[o]*(x[o]-m)**4 for o in w),
            'expected absolute deviation from the mean':lambda:sum(w[o]*abs(x[o]-m) for o in w),'minimum possible value':lambda:min(law),'maximum possible value':lambda:max(law),
            'support size':lambda:len(law),'probability of a value above the mean':lambda:sum(p for a,p in law.items() if a>m),'probability of a value below the mean':lambda:sum(p for a,p in law.items() if a<m),
            'coefficient of variation squared':lambda:v/m**2,'collision probability':lambda:sum(p*p for p in law.values())}
        return ret('expectation' if k in ('expected value','mean') else k.replace(' ','_'),f[k]())
    if z:=re.fullmatch(r'probability that (.+?) equals ('+N+r')(?: given (.+))?',query):
        t,v,c=z.groups();x=s.rv(t);v=number(v);w=s.weights(s.event(c) if c else U)
        return ret('point_mass',sum(p for o,p in w.items() if x[o]==v))
    if z:=re.fullmatch(r'(.+?) quantile of (.+?)(?: given (.+))?',query):
        a,t,c=z.groups();a=number(a)
        if not 0<a<=1:return None
        x=s.rv(t);w=s.weights(s.event(c) if c else U);law=s.law(x,w)
        return ret('lower_quantile',next(x for x in sorted(law) if sum(v for y,v in law.items() if y<=x)>=a))
    if z:=re.fullmatch(r'(expected conditional variance|variance of conditional expectation) of (.+) across partition (.+)',query):
        k,t,ns=z.groups();es=s.partition(distinct_names(ns));x=s.rv(t);m,v=s.moments(x,s.weights(U));ev=F(0);vm=F(0)
        for e in es:
            pa=s.prob(e)
            if pa:
                me,ve=s.moments(x,s.weights(e));ev+=pa*ve;vm+=pa*(me-m)**2
        if ev+vm!=v:return None
        return ret(k.replace(' ','_'),ev if k.startswith('expected') else vm)
    if not A:return None
    support=tuple(o for o in s.S if P[o]);best={o:max(a[o] for a in A.values()) for o in support}
    ev={a:sum(P[o]*x[o] for o in support) for a,x in A.items()};minpay={a:min(x[o] for o in support) for a,x in A.items()};maxpay={a:max(x[o] for o in support) for a,x in A.items()}
    expected_regret={a:sum(P[o]*(best[o]-x[o]) for o in support) for a,x in A.items()};maxregret={a:max(best[o]-x[o] for o in support) for a,x in A.items()}
    if query in ('maximum expected payoff','expected value with perfect information','expected value of perfect information','maximin payoff','maximax payoff','minimax regret','minimum expected regret'):
        perfect=sum(P[o]*best[o] for o in support);v={'maximum expected payoff':max(ev.values()),'expected value with perfect information':perfect,'expected value of perfect information':perfect-max(ev.values()),'maximin payoff':max(minpay.values()),'maximax payoff':max(maxpay.values()),'minimax regret':min(maxregret.values()),'minimum expected regret':min(expected_regret.values())}
        return ret(query.replace(' ','_'),v[query])
    if z:=re.fullmatch(r'(expected payoff|worst-case payoff|best-case payoff|expected regret|maximum regret|probability of loss|probability of being optimal) of action ('+V+r')',query):
        k,a=z.groups();x=A[a];v={'expected payoff':lambda:ev[a],'worst-case payoff':lambda:minpay[a],'best-case payoff':lambda:maxpay[a],'expected regret':lambda:expected_regret[a],
           'maximum regret':lambda:maxregret[a],'probability of loss':lambda:sum(P[o] for o in support if x[o]<0),'probability of being optimal':lambda:sum(P[o] for o in support if x[o]==best[o])}[k]()
        return ret(k.replace(' ','_'),v)
    if z:=re.fullmatch(r'(?:which action (?:has|achieves|minimizes|maximizes) (?:the )?|action with )?(highest expected payoff|greatest worst-case payoff|greatest best-case payoff|lowest maximum regret|lowest expected regret|lowest payoff variance)',q):
        k=z[1];tables={'highest expected payoff':(ev,True),'greatest worst-case payoff':(minpay,True),'greatest best-case payoff':(maxpay,True),'lowest maximum regret':(maxregret,False),'lowest expected regret':(expected_regret,False),'lowest payoff variance':({a:s.moments(x,s.weights(U))[1] for a,x in A.items()},False)}
        v,high=tables[k];return ret('action_'+k.replace(' ','_'),unique_extreme(v,high),'symbol')
    if z:=re.fullmatch(r'(?:does|is) action ('+V+r') (strictly dominate|weakly dominate|first-order stochastically dominate) action ('+V+r')',q):
        a,k,b=z.groups();x,y=A[a],A[b]
        if k=='strictly dominate':v=all(x[o]>y[o] for o in support)
        elif k=='weakly dominate':v=all(x[o]>=y[o] for o in support) and any(x[o]>y[o] for o in support)
        else:
            xs,ys=s.law(x,s.weights(U)),s.law(y,s.weights(U));tails=[(sum(p for i,p in xs.items() if i>=t),sum(p for j,p in ys.items() if j>=t)) for t in set(xs)|set(ys)]
            v=all(a>=b for a,b in tails) and any(a>b for a,b in tails)
        return ret(k.replace(' ','_'),v,'bool')
    if z:=re.fullmatch(r'(expected payoff with information from|expected value of information from) partition (.+)',query):
        k,ns=z.groups();events=s.partition(distinct_names(ns));v=sum(max(sum(P[o]*a[o] for o in e) for a in A.values()) for e in events)
        return ret('information_payoff' if k.startswith('expected payoff') else 'information_value',v if k.startswith('expected payoff') else v-max(ev.values()))
    if z:=re.fullmatch(r'which action maximizes expected payoff given (.+)',q):
        w=s.weights(s.event(z[1]));v={a:sum(p*x[o] for o,p in w.items()) for a,x in A.items()};return ret('conditional_optimal_action',unique_extreme(v,True),'symbol')
    if z:=re.fullmatch(r'which action maximizes mean minus ('+N+r') times variance',q):
        v=number(z[1]);w=s.weights(U)
        if v<0:return None
        scores={a:ev[a]-v*s.moments(x,w)[1] for a,x in A.items()};return ret('mean_variance_criterion',unique_extreme(scores,True),'symbol')
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
