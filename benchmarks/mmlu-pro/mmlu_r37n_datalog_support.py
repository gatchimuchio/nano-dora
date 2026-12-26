# SPDX-License-Identifier: Apache-2.0
"""Safe finite positive Datalog with shared variables and least fixed-point semantics."""
import re
from functools import lru_cache
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import NAME,bind_bool,bind_text
from mmlu_r37n_argument_support import set_answer
from mmlu_r34n_constraints import guarded
VAR=r"\?[a-z][a-z0-9_]{0,15}"
def atom(s,ground=False):
    m=re.fullmatch(rf"({NAME})\(([^()]+)\)",s.strip())
    if not m:raise ValueError("predicate syntax")
    a=tuple(x.strip() for x in m[2].split(","))
    if not 1<=len(a)<=3 or any(not re.fullmatch(NAME if ground else rf"(?:{NAME}|{VAR})",x) for x in a):raise ValueError("atom terms")
    return m[1],a
def body(s):
    rs=tuple(atom(x) for x in s.split("&"))
    if not 1<=len(rs)<=6:raise ValueError("rule body size")
    return rs
def read(q):
    m=re.fullmatch(r"positive datalog: facts: (.+?); rules: (.+?)\. (.+)",clean(q))
    if not m:return None
    fs=tuple(atom(x,True) for x in m[1].split(";"));rs=[]
    if not 1<=len(fs)<=60 or len(set(fs))!=len(fs):raise ValueError("facts")
    for raw in m[2].split(";"):
        if raw.count(":-")!=1:raise ValueError("rule")
        head,tail=raw.split(":-");h=atom(head);b=body(tail)
        if not {x for x in h[1] if x.startswith("?")}<={x for a in b for x in a[1] if x.startswith("?")}:raise ValueError("unbound head variable")
        rs.append((h,b))
    if not 1<=len(rs)<=16 or len(set(rs))!=len(rs):raise ValueError("rules")
    sig={};domain=set()
    for p,args in (*fs,*(x for h,b in rs for x in (h,*b))):
        if p in sig and sig[p]!=len(args):raise ValueError("arity")
        sig[p]=len(args);domain.update(x for x in args if not x.startswith("?"))
    if len(domain)>20 or sum(len(domain)**a for a in sig.values())>12000:raise ValueError("ground fact budget")
    return fs,tuple(rs),sig,frozenset(domain),m[3]
def match(a,ground,env):
    if a[0]!=ground[0]:return None
    d=env.copy()
    for x,y in zip(a[1],ground[1]):
        if x.startswith("?"):
            if x in d and d[x]!=y:return None
            d[x]=y
        elif x!=y:return None
    return d
def solutions(b,fs):
    idx={}
    for f in fs:idx.setdefault(f[0],[]).append(f)
    envs=[{}];checks=0
    for a in b:
        nxt=set()
        for env in envs:
            for f in idx.get(a[0],()):
                checks+=1
                if checks>200000:raise ValueError("join operations budget")
                if (d:=match(a,f,env)) is not None:nxt.add(tuple(sorted(d.items())))
                if len(nxt)>50000:raise ValueError("join budget")
        envs=[dict(x) for x in nxt]
        if not envs:break
    return envs
@lru_cache(maxsize=16)
def closure(fs,rs):
    s=set(fs);rounds={f:0 for f in fs}
    for i in range(1,12001):
        nxt=set()
        for h,b in rs:
            for env in solutions(b,s):nxt.add((h[0],tuple(env.get(x,x) for x in h[1])))
        nxt-=s
        if not nxt:return frozenset(s),rounds
        if len(s)+len(nxt)>12000:raise ValueError("fact budget")
        rounds.update((f,i) for f in nxt);s.update(nxt)
        if i>=200:raise ValueError("iteration budget")
    raise ValueError("closure budget")
def check(a,sig,domain):
    if a[0] not in sig or len(a[1])!=sig[a[0]] or any(x not in domain and not x.startswith("?") for x in a[1]):raise ValueError("unknown predicate/constant")
    return a
