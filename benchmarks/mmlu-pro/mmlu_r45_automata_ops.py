# SPDX-License-Identifier: Apache-2.0
"""Finite deterministic automata: closed states, full transition tables,
bounded input words, language reachability, equivalence, finite-word counting.
No language or transition is inferred from candidate strings.
"""
from collections import deque
from fractions import Fraction
from itertools import product,combinations
import re
from mmlu_r45_ops_common import answer,bfs,distinct_names,safe_infer,symbol
V=r"([a-z][a-z0-9_]{0,23})"

class DFA:
    def __init__(self,S,A,start,F,T):
        self.S=frozenset(S);self.A=tuple(sorted(A));self.start=start;self.F=frozenset(F);self.T=T
        if not self.S or not self.A or start not in self.S or not self.F<=self.S:raise ValueError("invalid DFA")
        if set(T)!=set(product(self.S,self.A)) or any(x not in self.S for x in T.values()):raise ValueError("DFA transition table must be total and closed")
        self.adj={s:{T[s,a] for a in self.A} for s in self.S};self.rev={s:set() for s in self.S}
        for x,VV in self.adj.items():
            for y in VV:self.rev[y].add(x)
        self.reachable=frozenset(bfs(self.adj,start))
        self.coaccessible=frozenset(x for f in self.F for x in bfs(self.rev,f))
        self.trace=f"complete DFA states={sorted(self.S)}; alphabet={list(self.A)}; start={start}; accepting={sorted(self.F)}; transitions={sorted(T.items())}"
    def run(self,state,word):
        if state not in self.S:raise ValueError("unknown state")
        trace=[state]
        for a in word:
            state=self.T[state,a];trace.append(state)
        return tuple(trace)
    def word(self,s):
        if s in ("empty","epsilon","ε"):return ()
        s=s.strip("[]()\"'")
        if "," not in s and all(len(x)==1 for x in self.A):
            a=tuple(symbol(x) for x in s)
        else: a=tuple(symbol(x) for x in s.split(","))
        if len(a)>100 or any(x not in self.A for x in a):raise ValueError("word outside stated alphabet")
        return a
    def counts(self,state,n):
        if state not in self.S or not 0<=n<=100:raise ValueError("word count bound")
        cnt={x:int(x==state) for x in self.S}
        for _ in range(n):
            cur={x:0 for x in self.S}
            for x in self.S:
                for a in self.A:cur[self.T[x,a]]+=cnt[x]
            cnt=cur
        return cnt
    def accepting_count(self,n,start=None):
        return sum(v for x,v in self.counts(self.start if start is None else start,n).items() if x in self.F)
    def accept_dist(self,s):
        d=bfs(self.adj,s)
        if not self.F&set(d):raise ValueError("no accepted word")
        return min(d[x] for x in self.F if x in d)
    def infinite(self):
        useful=self.reachable&self.coaccessible
        if not useful:return False
        # A reachable cycle with an accepting continuation pumps arbitrarily.
        return any(any(a in bfs(self.adj,b) for b in self.adj[a] if b in useful) for a in useful)
    def partition(self,reachable_only=False):
        S=self.reachable if reachable_only else self.S
        P=tuple(x for x in (frozenset(S&self.F),frozenset(S-self.F)) if x)
        while True:
            idx={x:i for i,b in enumerate(P) for x in b};Q=[]
            for block in P:
                groups={}
                for x in block:
                    key=tuple(idx[self.T[x,a]] for a in self.A);groups.setdefault(key,set()).add(x)
                Q.extend(frozenset(g) for g in groups.values())
            if set(P)==set(Q):return P
            P=tuple(Q)
    def distinguishing_distance(self,x,y):
        if x not in self.S or y not in self.S:raise ValueError("unknown state")
        d={(x,y):0};q=deque([(x,y)])
        while q:
            x,y=q.popleft()
            if (x in self.F)!=(y in self.F):return d[x,y]
            for a in self.A:
                z=(self.T[x,a],self.T[y,a])
                if z not in d:d[z]=d[x,y]+1;q.append(z)
        raise ValueError("equivalent; no distinguishing word")
    def count_all(self):
        if self.infinite():raise ValueError("infinite accepted language")
        # Every accepted word visits each useful state at most once.
        return sum(self.accepting_count(n) for n in range(len(self.reachable&self.coaccessible)))
    def longest_accepted(self):
        if self.infinite():raise ValueError("infinite accepted language")
        values=[n for n in range(len(self.reachable&self.coaccessible)) if self.accepting_count(n)]
        if not values:raise ValueError("empty accepted language")
        return max(values)

def parse(parts):
    if len(parts)!=5:return None
    a=re.fullmatch(r"(?:the|a) (?:complete )?(?:dfa|deterministic finite automaton) has states:? (.+)",parts[0])
    b=re.fullmatch(r"(?:its|the) alphabet is:? (.+)",parts[1])
    c=re.fullmatch(r"(?:its|the) start state is "+V,parts[2])
    d=re.fullmatch(r"(?:its|the) accepting states are:? (.+)",parts[3])
    e=re.fullmatch(r"(?:its|the) (?:complete )?transition list is:? (.+)",parts[4])
    if not all((a,b,c,d,e)):return None
    S=distinct_names(a[1],limit=30);A=distinct_names(b[1],limit=12);start=c[1];F=distinct_names(d[1],empty=True,limit=30)
    pat=r"\(([a-z][a-z0-9_]{0,23})\s*,\s*([a-z][a-z0-9_]{0,23})\s*,\s*([a-z][a-z0-9_]{0,23})\)"
    if not re.fullmatch(pat+r"(?:\s*,\s*"+pat+r")*",e[1]):return None
    T={}
    for x,y,z in re.findall(pat,e[1]):
        if (x,y) in T:return None
        T[x,y]=z
    return DFA(S,A,start,F,T)

def solve(parts,q):
    a=parse(parts)
    if a is None:return None
    def ret(rule,v,kind="number"):return answer("dfa_"+rule,v,kind,a.trace)
    query=re.sub(r"^(?:what is the |what are the |what is |calculate the |find the |give the )","",q)
    common={"number of states":lambda:len(a.S),"alphabet size":lambda:len(a.A),"number of transitions":lambda:len(a.T),
      "number of accepting states":lambda:len(a.F),"number of reachable states":lambda:len(a.reachable),
      "number of unreachable states":lambda:len(a.S-a.reachable),
      "number of states from which acceptance is reachable":lambda:len(a.coaccessible),
      "number of useful states":lambda:len(a.reachable&a.coaccessible),
      "number of states that cannot reach acceptance":lambda:len(a.S-a.coaccessible),
      "number of self loop transitions":lambda:sum(x==s for (s,y),x in a.T.items()),
      "number of absorbing states":lambda:sum(all(a.T[x,s]==x for s in a.A) for x in a.S),
      "minimum accepted word length":lambda:a.accept_dist(a.start),
      "maximum accepted word length":a.longest_accepted,"total number of accepted words":a.count_all,
      "number of equivalence classes of all states":lambda:len(a.partition()),
      "number of states in the minimal reachable dfa":lambda:len(a.partition(True)),
    }
    if query in common:return ret(query.replace(" ","_"),common[query]())
    sets={"reachable states":lambda:a.reachable,"unreachable states":lambda:a.S-a.reachable,
      "accepting reachable states":lambda:a.F&a.reachable,"states from which acceptance is reachable":lambda:a.coaccessible,
      "states that cannot reach acceptance":lambda:a.S-a.coaccessible,
      "useful states":lambda:a.reachable&a.coaccessible,
      "absorbing states":lambda:frozenset(x for x in a.S if all(a.T[x,s]==x for s in a.A))}
    if query in sets:return ret(query.replace(" ","_"),sets[query](),"set")
    checks={"is the accepted language empty":lambda:not a.F&a.reachable,
      "is the accepted language universal":lambda:a.reachable<=a.F,
      "is the accepted language infinite":a.infinite,
      "is the accepted language finite":lambda:not a.infinite(),
      "is every state reachable":lambda:a.reachable==a.S,
      "is the dfa minimal including reachability":lambda:a.reachable==a.S and len(a.partition())==len(a.S)}
    if q in checks:return ret(q.replace(" ","_"),bool(checks[q]()),"bool")
    if z:=re.fullmatch(r"number of (accepted|rejected) words of length (\d{1,3})",query):
        op,k=z.groups();k=int(k);v=a.accepting_count(k)
        return ret(op+"_word_count",v if op=="accepted" else len(a.A)**k-v)
    if z:=re.fullmatch(r"number of accepted words of length at most (\d{1,3})",query):
        k=int(z[1])
        if k>100:return None
        return ret("accepted_word_cumulative_count",sum(a.accepting_count(i) for i in range(k+1)))
    if z:=re.fullmatch(r"fraction of words of length (\d{1,3}) (?:that are|which are) accepted",query):
        k=int(z[1]);return ret("uniform_word_acceptance",Fraction(a.accepting_count(k),len(a.A)**k))
    if z:=re.fullmatch(r"number of words of length (\d{1,3}) ending at state "+V,query):
        k,x=z.groups();return ret("state_endpoint_count",a.counts(a.start,int(k))[x])
    if z:=re.fullmatch(r"states reachable after exactly (\d{1,3}) inputs",query):
        cnt=a.counts(a.start,int(z[1]));return ret("exact_length_reachable_set",frozenset(x for x,n in cnt.items() if n),"set")
    if z:=re.fullmatch(r"number of states reachable after exactly (\d{1,3}) inputs",query):
        cnt=a.counts(a.start,int(z[1]));return ret("exact_length_reachable_count",sum(n>0 for n in cnt.values()))
    if z:=re.fullmatch(r"(?:final state|ending state) after (?:the )?word (.+)",query):
        return ret("word_endpoint",a.run(a.start,a.word(z[1]))[-1],"symbol")
    if z:=re.fullmatch(r"(?:final state|ending state) from state "+V+" after (?:the )?word (.+)",query):
        return ret("state_word_endpoint",a.run(z[1],a.word(z[2]))[-1],"symbol")
    if z:=re.fullmatch(r"number of distinct states visited while reading (?:the )?word (.+)",query):
        return ret("visited_states_count",len(set(a.run(a.start,a.word(z[1])))))
    if z:=re.fullmatch(r"number of accepting states visited counting repetition while reading (?:the )?word (.+)",query):
        return ret("accepting_visits",sum(x in a.F for x in a.run(a.start,a.word(z[1]))))
    if z:=re.fullmatch(r"is (?:the )?word (.+) accepted",q):
        return ret("accepts_word",a.run(a.start,a.word(z[1]))[-1] in a.F,"bool")
    if z:=re.fullmatch(r"minimum accepted word length from state "+V,query):
        return ret("state_accept_distance",a.accept_dist(z[1]))
    if z:=re.fullmatch(r"minimum inputs required to reach state "+V,query):
        return ret("state_distance",bfs(a.adj,a.start)[z[1]])
    if z:=re.fullmatch(r"are states "+V+" and "+V+" equivalent",q):
        x,y=z.groups()
        if x not in a.S or y not in a.S:return None
        return ret("state_equivalence",any(x in P and y in P for P in a.partition()),"bool")
    if z:=re.fullmatch(r"minimum length of a word distinguishing states "+V+" and "+V,query):
        return ret("distinguishing_word_length",a.distinguishing_distance(z[1],z[2]))
    if z:=re.fullmatch(r"equivalence class of state "+V,query):
        if z[1] not in a.S:return None
        return ret("equivalence_class",next(P for P in a.partition() if z[1] in P),"set")
    if z:=re.fullmatch(r"is state "+V+" reachable",q):
        if z[1] not in a.S:return None
        return ret("reachable_membership",z[1] in a.reachable,"bool")
    if z:=re.fullmatch(r"can state "+V+" reach an accepting state",q):
        if z[1] not in a.S:return None
        return ret("can_accept",z[1] in a.coaccessible,"bool")
    return None

def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
