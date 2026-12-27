# SPDX-License-Identifier: Apache-2.0
"""Exact nondeterministic labelled transition relations and trace properties."""
import re
from collections import deque
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import bind_bool
N=r"[a-z][a-z0-9_]{0,15}"

def read(q):
    s=re.fullmatch(r"labelled transition system: states=\{([^{}]+)\}; events=\{([^{}]+)\}; transitions=\{([^{}]*)\}\. (.+)",clean(q))
    if not s:return None
    def parse_names(x):
        ys=tuple(t.strip() for t in x.split(","))
        if not ys or len(ys)!=len(set(ys)) or any(not re.fullmatch(N,y) for y in ys):raise ValueError("names")
        return frozenset(ys)
    states,events=parse_names(s[1]),parse_names(s[2])
    if len(states)>18 or len(events)>12:raise ValueError("budget")
    d={(x,e):set() for x in states for e in events}
    for t in s[3].split(",") if s[3].strip() else ():
        p=re.fullmatch(rf"\s*({N})\s*-\s*({N})\s*->\s*({N})\s*",t)
        if p is None or p[1] not in states or p[3] not in states or p[2] not in events:raise ValueError("transition")
        if p[3] in d[p[1],p[2]]:raise ValueError("duplicate")
        d[p[1],p[2]].add(p[3])
    return states,events,{k:frozenset(v) for k,v in d.items()},s[4]

def reachable(d,events,start):
    levels={start:0};todo=deque([start])
    while todo:
        v=todo.popleft()
        for e in events:
            for w in d[v,e]:
                if w not in levels:levels[w]=levels[v]+1;todo.append(w)
    return levels

def advance(d,ss,e):
    return frozenset(w for v in ss for w in d[v,e])

def compare_trace(d,events,a,b,equivalent):
    # Compare prefix-closed languages of all finite execution traces. Both empty
    # trace languages contain epsilon; no acceptance-state assumption is made.
    pair=(frozenset([a]),frozenset([b]));todo=deque([pair]);seen={pair}
    while todo:
        x,y=todo.popleft()
        if (x and not y) or equivalent and (y and not x):return False
        for e in sorted(events):
            z=(advance(d,x,e),advance(d,y,e))
            if z not in seen:seen.add(z);todo.append(z)
            if len(seen)>20000:raise ValueError("subset bound")
    return True

def simulate(states,events,d,both):
    rel={(a,b) for a in states for b in states}
    while True:
        nxt=set()
        for a,b in rel:
            def ok(x,y,rev):
                return all(any(((v,u) if rev else (u,v)) in rel for v in d[y,e]) for e in events for u in d[x,e])
            if ok(a,b,False) and (not both or ok(b,a,True)):nxt.add((a,b))
        if nxt==rel:return rel
        rel=nxt

def set_result(v,choices,rule,trace):
    hits=[]
    for i,c in enumerate(choices):
        m=re.fullmatch(r"\{([^{}]*)\}",clean(c))
        if m is None:continue
        s=tuple(x.strip() for x in m[1].split(",")) if m[1] else ()
        if len(s)==len(set(s)) and frozenset(s)==v:hits.append(i)
    return (hits[0],rule,trace,repr(sorted(v))) if len(hits)==1 else None

def infer(q,choices):
    try:
        r=read(q)
        if r is None:return None
        states,events,d,target=r
        tr="explicit labelled edge relation; finite reachability or greatest fixed point"
        if m:=re.fullmatch(rf"(?:what is the set of states reachable from|which set of states is reachable from) ({N})",target):
            if m[1] in states:return set_result(frozenset(reachable(d,events,m[1])),choices,"r38_lts_reachable_set",tr)
        if m:=re.fullmatch(rf"how many states are reachable from ({N})",target):
            if m[1] in states:return result("r38_lts_reachable_count",tr,len(reachable(d,events,m[1])),choices)
        if m:=re.fullmatch(rf"(?:what is the minimum number of events|how many events at minimum) (?:needed )?to reach ({N}) from ({N})",target):
            if m[1] in states and m[2] in states and m[1] in (lev:=reachable(d,events,m[2])):return result("r38_lts_distance",tr,lev[m[1]],choices)
        if m:=re.fullmatch(rf"is a deadlock reachable from ({N})",target):
            if m[1] in states:return bind_bool(choices,any(not any(d[v,e] for e in events) for v in reachable(d,events,m[1])),"r38_lts_deadlock",tr)
        if m:=re.fullmatch(rf"can ({N}) execute trace \(([^()]*)\)",target):
            if m[1] not in states:return None
            seq=tuple(x.strip() for x in m[2].split(",")) if m[2] else ()
            if len(seq)>100 or not set(seq)<=events:return None
            cur=frozenset([m[1]])
            for e in seq:cur=advance(d,cur,e)
            return bind_bool(choices,bool(cur),"r38_lts_trace",tr)
        if m:=re.fullmatch(rf"what is the set of possible final states from ({N}) after trace \(([^()]*)\)",target):
            if m[1] not in states:return None
            seq=tuple(x.strip() for x in m[2].split(",")) if m[2] else ()
            if len(seq)>100 or not set(seq)<=events:return None
            cur=frozenset([m[1]])
            for e in seq:cur=advance(d,cur,e)
            return set_result(cur,choices,"r38_lts_trace_state_set",tr)
        if m:=re.fullmatch(rf"are ({N}) and ({N}) (trace equivalent|strongly bisimilar)",target):
            if {m[1],m[2]}<=states:
                v=compare_trace(d,events,m[1],m[2],True) if m[3]=="trace equivalent" else (m[1],m[2]) in simulate(states,events,d,True)
                return bind_bool(choices,v,"r38_lts_"+("trace_equivalence" if m[3]=="trace equivalent" else "bisimulation"),tr)
        if m:=re.fullmatch(rf"is every trace of ({N}) also a trace of ({N})",target):
            if {m[1],m[2]}<=states:return bind_bool(choices,compare_trace(d,events,m[1],m[2],False),"r38_lts_trace_inclusion",tr)
        if m:=re.fullmatch(rf"does ({N}) strongly simulate ({N})",target):
            if {m[1],m[2]}<=states:return bind_bool(choices,(m[2],m[1]) in simulate(states,events,d,False),"r38_lts_simulation",tr)
    except (ValueError,TypeError,OverflowError):return None
    return None
