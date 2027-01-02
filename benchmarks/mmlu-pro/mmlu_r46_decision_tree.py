# SPDX-License-Identifier: Apache-2.0
"""Finite sequential decision/chance trees, exact backward induction.

Decision nodes optimize a declared objective; chance nodes use complete
probability laws. Distinct criteria are separately evaluated. Tied policies
are not silently tie-broken; induced law queries require the same law for all
optimal positive-probability alternatives.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import prod
import re
from mmlu_r46_reasoning_common import V,N,distinct_names,number,query_body,op,safe_infer,unique_extreme

class Tree:
    def __init__(self,p):
        z=re.fullmatch(r'the complete decision tree starts at node ('+V+r')',p[0])
        if not z:raise ValueError('decision tree boundary')
        self.root=z[1];self.kind={};self.edges={};self.pay={}
        for s in p[1:]:
            if z:=re.fullmatch(r'terminal node ('+V+r') has payoff ('+N+r')',s):
                k,x=z.groups()
                if k in self.kind:raise ValueError('duplicate node')
                self.kind[k]='terminal';self.pay[k]=number(x);self.edges[k]=();continue
            if z:=re.fullmatch(r'decision node ('+V+r') can choose (.+)',s):
                k,t=z.groups();ns=distinct_names(t,limit=12)
                if k in self.kind:raise ValueError('duplicate node')
                self.kind[k]='decision';self.edges[k]=tuple((x,None) for x in ns);continue
            if z:=re.fullmatch(r'chance node ('+V+r') has branches (.+)',s):
                k,t=z.groups();pattern=r'('+V+r')\s*:\s*('+N+r')'
                if not re.fullmatch(pattern+r'(?:\s*,\s*'+pattern+r')*',t) or k in self.kind:raise ValueError('invalid chance branches')
                a=tuple((x,number(v)) for x,v in re.findall(pattern,t))
                if len(a)>12 or len({x for x,v in a})!=len(a) or any(v<0 for x,v in a) or sum(v for x,v in a)!=1:raise ValueError('incomplete chance law')
                self.kind[k]='chance';self.edges[k]=a;continue
            raise ValueError('unrecognized sequential tree premise')
        if self.root not in self.kind or not 1<=len(self.kind)<=45:raise ValueError('missing root or oversized tree')
        parents=defaultdict(int)
        for k,es in self.edges.items():
            for x,v in es:
                if x not in self.kind:raise ValueError('missing child')
                parents[x]+=1
        if parents[self.root] or any(parents[k]!=1 for k in self.kind if k!=self.root):raise ValueError('not a tree')
        self.depth={self.root:0};todo=[self.root]
        for k in todo:
            for x,v in self.edges[k]:
                if x in self.depth:raise ValueError('cyclic dependency')
                self.depth[x]=self.depth[k]+1;todo.append(x)
        if set(self.depth)!=set(self.kind):raise ValueError('disconnected tree')
        self.order=tuple(reversed(todo));self.policy_count={}
        for k in self.order:
            v=prod(self.policy_count[x] for x,p in self.edges[k])
            self.policy_count[k]=v*len(self.edges[k]) if self.kind[k]=='decision' else v
    def evaluate(self,criterion='ev',transform=lambda x:x,discount=F(1)):
        V={};opts={};counts={}
        for k in self.order:
            t=self.kind[k];es=self.edges[k]
            if t=='terminal':V[k]=transform(self.pay[k]);counts[k]=1;continue
            if t=='decision':
                v=(min if criterion=='min_ev' else max)(V[x] for x,p in es);ch=tuple(x for x,p in es if V[x]==v);opts[k]=ch
                # Overall deterministic contingent policies include choices in
                # off-path branches. For each optimal selected branch, other
                # branch policies remain unrestricted.
                counts[k]=sum(counts[x]*prod(self.policy_count[y] for y,p in es if y!=x) for x in ch);V[k]=discount*v;continue
            positive=tuple((x,p) for x,p in es if p)
            if criterion=='maximin':
                V[k]=discount*min(V[x] for x,p in positive)
                # Policy count under a sentinel maximin threshold is not the
                # product of local argmax counts; deliberately not exposed.
            elif criterion=='maximax':V[k]=discount*max(V[x] for x,p in positive)
            else:V[k]=discount*sum(p*V[x] for x,p in positive)
            counts[k]=prod(counts[x] if p else self.policy_count[x] for x,p in es)
        return V,opts,counts
    def law(self,k,criterion='ev',uniform=False):
        V,opts,count=self.evaluate(criterion);D={}
        for node in self.order:
            t=self.kind[node];es=self.edges[node]
            if t=='terminal':D[node]={node:F(1)};continue
            if t=='decision' and not uniform:
                children=opts[node];m=[D[c] for c in children]
                if any(v is None for v in m) or any(v!=m[0] for v in m):D[node]=None
                else:D[node]=m[0]
                continue
            weights=tuple((x,F(1,len(es))) for x,p in es) if t=='decision' else tuple((x,p) for x,p in es if p)
            if any(D[x] is None for x,p in weights):D[node]=None;continue
            d=defaultdict(F)
            for x,p in weights:
                for y,w in D[x].items():d[y]+=p*w
            D[node]=dict(d)
        law=D[k]
        if law is None or sum(law.values())!=1:raise ValueError('optimal terminal law not unique')
        if not uniform and criterion in ('ev','min_ev') and sum(self.pay[x]*p for x,p in law.items())!=V[k]:raise ValueError('law failed backward-value check')
        return law
    def reachable(self,k):
        if k not in self.kind:raise ValueError('unknown node')
        got=[k]
        for x in got:got.extend(y for y,p in self.edges[x])
        return frozenset(got)

def solve(p,q):
    T=Tree(p);scores,opts,counts=T.evaluate();query=query_body(q);root=T.root
    trace=f'closed root={root}; node types={T.kind}; branches={T.edges}; terminal payoffs={T.pay}; backward expected values={scores}'
    def ret(k,v,kind='number'):return op('decision_tree_'+k,v,trace,kind)
    if query in ('optimal expected payoff','minimum expected payoff','optimal guaranteed payoff','maximum possible payoff','number of deterministic contingent policies','number of optimal deterministic contingent policies','maximum tree depth','number of leaf nodes','number of decision nodes','number of chance nodes','number of nodes'):
        d={'optimal expected payoff':lambda:scores[root],'minimum expected payoff':lambda:T.evaluate('min_ev')[0][root],
           'optimal guaranteed payoff':lambda:T.evaluate('maximin')[0][root],'maximum possible payoff':lambda:T.evaluate('maximax')[0][root],
           'number of deterministic contingent policies':lambda:T.policy_count[root],'number of optimal deterministic contingent policies':lambda:counts[root],
           'maximum tree depth':lambda:max(T.depth.values()),'number of leaf nodes':lambda:len(T.pay),'number of decision nodes':lambda:sum(x=='decision' for x in T.kind.values()),
           'number of chance nodes':lambda:sum(x=='chance' for x in T.kind.values()),'number of nodes':lambda:len(T.kind)}
        return ret(query.replace(' ','_'),d[query]())
    if z:=re.fullmatch(r'(expected optimal payoff|minimum expected payoff|guaranteed optimal payoff|maximum possible payoff|number of deterministic contingent policies|number of optimal deterministic contingent policies) from node ('+V+r')',query):
        k,a=z.groups();d={'expected optimal payoff':lambda:scores[a],'minimum expected payoff':lambda:T.evaluate('min_ev')[0][a],'guaranteed optimal payoff':lambda:T.evaluate('maximin')[0][a],'maximum possible payoff':lambda:T.evaluate('maximax')[0][a],
         'number of deterministic contingent policies':lambda:T.policy_count[a],'number of optimal deterministic contingent policies':lambda:counts[a]}
        return ret('node_'+k.replace(' ','_'),d[k]())
    if z:=re.fullmatch(r'(optimal choice|all optimal choices|number of optimal choices|unique maximin choice|unique minimum-expected-payoff choice) at node ('+V+r')',query):
        k,a=z.groups()
        if T.kind[a]!='decision':return None
        cs=opts[a] if k in ('optimal choice','all optimal choices','number of optimal choices') else T.evaluate('maximin' if k=='unique maximin choice' else 'min_ev')[1][a]
        if k=='all optimal choices':return ret('optimal_choices',frozenset(cs),'set')
        if k=='number of optimal choices':return ret('optimal_choice_count',len(cs))
        return ret(k.replace(' ','_').replace('-','_'),cs[0],'symbol') if len(cs)==1 else None
    if z:=re.fullmatch(r'expected payoff after choosing ('+V+r') at node ('+V+r')',query):
        a,b=z.groups()
        if T.kind[b]!='decision' or a not in {x for x,v in T.edges[b]}:return None
        return ret('conditioned_decision_value',scores[a])
    if z:=re.fullmatch(r'expected opportunity loss from choosing ('+V+r') at node ('+V+r')',query):
        a,b=z.groups()
        if T.kind[b]!='decision' or a not in {x for x,v in T.edges[b]}:return None
        return ret('decision_regret',scores[b]-scores[a])
    if z:=re.fullmatch(r'does choosing ('+V+r') at node ('+V+r') maximize expected payoff',q):
        a,b=z.groups()
        if T.kind[b]!='decision' or a not in {x for x,v in T.edges[b]}:return None
        return ret('choice_optimality',a in opts[b],'bool')
    if z:=re.fullmatch(r'(optimal expected utility with squared payoff|optimal expected absolute payoff|maximum probability of payoff at least ('+N+r')|maximum probability of payoff below ('+N+r')|optimal expected discounted payoff with discount ('+N+r'))',query):
        k,a,b,g=z.groups();discount=F(1);f=lambda x:x
        if k.startswith('optimal expected utility'):f=lambda x:x*x
        elif k.startswith('optimal expected absolute'):f=abs
        elif a is not None:f=lambda x:F(x>=number(a))
        elif b is not None:f=lambda x:F(x<number(b))
        else:
            discount=number(g)
            if not 0<discount<=1:return None
        return ret('expected_squared_utility' if k.startswith('optimal expected utility') else 'expected_absolute_utility' if k.startswith('optimal expected absolute') else 'threshold_probability' if a is not None else 'loss_threshold_probability' if b is not None else 'discounted_value',T.evaluate(transform=f,discount=discount)[0][root])
    if z:=re.fullmatch(r'(probability of terminal ('+V+r')|probability of negative payoff|probability of payoff at least ('+N+r')|expected payoff|variance of payoff|minimum possible payoff|maximum possible payoff|number of reachable positive-probability terminals|most probable terminal) under (?:the )?(optimal|uniform random) policy(?: from node ('+V+r'))?',query):
        k,term,t,policy,node=z.groups();D=T.law(node or root,uniform=policy=='uniform random');m=sum(T.pay[x]*p for x,p in D.items())
        if term is not None:
            if term not in T.pay:return None
            return ret('terminal_probability_'+policy.replace(' ','_'),D.get(term,F(0)))
        if t is not None:return ret('payoff_threshold_probability',sum(v for x,v in D.items() if T.pay[x]>=number(t)))
        if k=='most probable terminal':return ret('modal_terminal',unique_extreme(D,True),'symbol')
        d={'probability of negative payoff':lambda:sum(v for x,v in D.items() if T.pay[x]<0),'expected payoff':lambda:m,'variance of payoff':lambda:sum(v*(T.pay[x]-m)**2 for x,v in D.items()),
           'minimum possible payoff':lambda:min(T.pay[x] for x in D),'maximum possible payoff':lambda:max(T.pay[x] for x in D),
           'number of reachable positive-probability terminals':lambda:len(D)}
        return ret(k.replace(' ','_').replace('-','_')+'_'+policy.replace(' ','_'),d[k]())
    if z:=re.fullmatch(r'number of terminal descendants of node ('+V+r')',query):return ret('subtree_terminal_count',sum(x in T.pay for x in T.reachable(z[1])))
    if z:=re.fullmatch(r'depth of node ('+V+r')',query):return ret('node_depth',T.depth[z[1]])
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
