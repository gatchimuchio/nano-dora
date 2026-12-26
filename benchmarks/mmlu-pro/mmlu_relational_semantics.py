# SPDX-License-Identifier: Apache-2.0
"""Evaluate full finite relational models: quantifiers, predicates and equality.

The input explicitly supplies the entire domain and each relation's complete
extension. Empty extensions require a declared arity. Quantified variables
are lexically scoped; every atom is validated even in a short-circuited branch.
"""
from __future__ import annotations
from collections import defaultdict
import re
from mmlu_model_support import clean,result
ID=r"[a-z][a-z0-9_]*"
RESERVED={"and","or","not","forall","exists","all","some","iff","implies","true","false"}
_TOKEN=re.compile(r"\s*(<->|->|!=|=|[():,~!&|]|"+ID+r")")

class Parser:
    def __init__(self,s):
        s=clean(s).replace("∀","forall ").replace("∃","exists ").replace("¬","not ").replace("∧"," and ").replace("∨"," or ").replace("→"," -> ").replace("↔"," <-> ")
        self.words=[]
        i=0
        while i<len(s):
            m=_TOKEN.match(s,i)
            if not m:raise ValueError("unsupported token")
            self.words.append(m[1]);i=m.end()
        if len(self.words)>500:raise ValueError("bounded formula")
        self.i=0
    def peek(self):return self.words[self.i] if self.i<len(self.words) else ""
    def take(self,w=None):
        p=self.peek()
        if not p or w is not None and p!=w:raise ValueError("syntax")
        self.i+=1;return p
    def name(self):
        w=self.take()
        if w in RESERVED or not re.fullmatch(ID,w):raise ValueError("identifier")
        return w
    def parse(self):
        f=self.expr(0)
        if self.peek():raise ValueError("trailing")
        return f
    def expr(self,depth):
        if depth>40:raise ValueError("depth")
        l=self.disj(depth+1)
        if self.peek() in ("->","implies","<->","iff"):
            op=self.take()
            return ("implies" if op in ("->","implies") else "iff",l,self.expr(depth+1))
        return l
    def disj(self,depth):
        p=self.conj(depth+1)
        while self.peek() in ("or","|"):
            self.take();p=("or",p,self.conj(depth+1))
        return p
    def conj(self,depth):
        p=self.factor(depth+1)
        while self.peek() in ("and","&"):
            self.take();p=("and",p,self.factor(depth+1))
        return p
    def factor(self,depth):
        if depth>40:raise ValueError("depth")
        t=self.peek()
        if t in ("not","~","!"):
            self.take();return ("not",self.factor(depth+1))
        if t in ("forall","exists","all","some"):
            self.take();v=self.name();self.take(":")
            return ("forall" if t in ("forall","all") else "exists",v,self.expr(depth+1))
        if t=="(":
            self.take("(");r=self.expr(depth+1);self.take(")");return r
        if t in ("true","false"):return ("literal",self.take()=="true")
        n=self.name()
        if self.peek() in ("=","!="):
            op=self.take();return ("eq" if op=="=" else "neq",n,self.name())
        self.take("(");terms=[self.name()]
        while self.peek()==",":self.take();terms.append(self.name())
        self.take(")")
        return ("atom",n,tuple(terms))

def _csv(s):
    t=tuple(x.strip() for x in s.split(",") if x.strip())
    if len(t)!=len(set(t)) or any(not re.fullmatch(ID,x) or x in RESERVED for x in t):raise ValueError("domain")
    return t

def _model(s):
    parts=s.split(";")
    d=re.fullmatch(r"\s*domain\s*=\s*\[([^\[\]]*)\]\s*",parts.pop(0))
    if not d:raise ValueError("missing domain")
    domain=_csv(d[1])
    if not 1<=len(domain)<=24 or len(parts)>20:raise ValueError("model size")
    ext={}
    for seg in parts:
        m=re.fullmatch(r"\s*("+ID+r")(?:/([1-3]))?\s*=\s*\[([^\[\]]*)\]\s*",seg)
        if not m or m[1] in RESERVED or m[1] in ext:raise ValueError("relations")
        raw=m[3].strip();declared=int(m[2]) if m[2] else None
        if raw.startswith("("):
            if not re.fullmatch(r"\(\s*"+ID+r"(?:\s*,\s*"+ID+r"){0,2}\s*\)(?:\s*,\s*\(\s*"+ID+r"(?:\s*,\s*"+ID+r"){0,2}\s*\))*",raw):raise ValueError("tuple syntax")
            tuples=tuple(tuple(x.strip() for x in s.split(",")) for s in re.findall(r"\(([^()]*)\)",raw))
        elif raw:
            if not re.fullmatch(ID+r"(?:\s*,\s*"+ID+r")*",raw):raise ValueError("unary syntax")
            tuples=tuple((x.strip(),) for x in raw.split(","))
        else:tuples=()
        arity=declared or (len(tuples[0]) if tuples else None)
        if arity is None or any(len(t)!=arity or any(x not in domain for x in t) for t in tuples):raise ValueError("relation arity")
        if len(tuples)!=len(set(tuples)):raise ValueError("duplicate tuple")
        ext[m[1]]=(arity,frozenset(tuples))
    if not ext:raise ValueError("relations missing")
    return domain,ext

def _validate(f,domain,relations,scope=frozenset()):
    op=f[0]
    known=set(domain)|set(scope)
    if op=="atom":
        if f[1] not in relations or relations[f[1]][0]!=len(f[2]) or not set(f[2])<=known:raise ValueError("unbound atom")
    elif op in ("eq","neq"):
        if any(v not in known for v in f[1:]):raise ValueError("unbound equality")
    elif op in ("forall","exists"):
        if f[1] in domain:raise ValueError("variable shadows constant")
        _validate(f[2],domain,relations,scope|{f[1]})
    elif op=="not":_validate(f[1],domain,relations,scope)
    elif op!="literal":
        _validate(f[1],domain,relations,scope);_validate(f[2],domain,relations,scope)

def _truth(f,domain,relations,env,budget):
    budget[0]-=1
    if budget[0]<0:raise ValueError("evaluation budget")
    op=f[0]
    if op=="literal":return f[1]
    if op=="atom":return tuple(env.get(x,x) for x in f[2]) in relations[f[1]][1]
    if op in ("eq","neq"):
        eq=env.get(f[1],f[1])==env.get(f[2],f[2]);return eq if op=="eq" else not eq
    if op in ("forall","exists"):
        vals=(_truth(f[2],domain,relations,{**env,f[1]:a},budget) for a in domain)
        return all(vals) if op=="forall" else any(vals)
    a=_truth(f[1],domain,relations,env,budget)
    if op=="not":return not a
    b=_truth(f[2],domain,relations,env,budget)
    return {"and":a and b,"or":a or b,"implies":not a or b,"iff":a==b}[op]

def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:finite relational model|finite first.order model|complete relational interpretation)\s*:\s*(.+?)\.\s*(.+)",q)
        if not m:return None
        domain,ext=_model(m[1]);ask=m[2];budget=[120000]
        def evaluate(s,env=None):
            f=Parser(s).parse();env=env or {}
            _validate(f,domain,ext,frozenset(env))
            return _truth(f,domain,ext,env,budget)
        trace="finite relational model: inspect all quantified valuations in supplied domain, respecting lexical scope and relation arity"
        s=re.fullmatch(r"(?:is|evaluate) (.+?)(?: (?:true|in this model))?",ask)
        if s:
            v=evaluate(s[1])
            yes={"true","yes"};no={"false","no"}
            hits=[i for i,c in enumerate(choices) if clean(c) in (yes if v else no)]
            return (hits[0],"relational_semantics_truth",trace,str(v).lower()) if len(hits)==1 else None
        s=re.fullmatch(r"(?:how many|count) (?:domain elements|elements|objects|values) satisfy ("+ID+r")\s*:\s*(.+)",ask)
        if s:
            if s[1] in domain:return None
            n=sum(evaluate(s[2],{s[1]:a}) for a in domain)
            return result("relational_semantics_count",trace,n,choices)
        s=re.fullmatch(r"which (?:of the following )?(?:formula|statement|sentence|proposition) is (true|false)(?: in (?:this|the) model)?",ask)
        if s:
            # Every alternative must parse; unsupported text cannot be
            # treated as false or silently excluded.
            truth=[evaluate(c) for c in choices];want=s[1]=="true"
            hits=[i for i,v in enumerate(truth) if v==want]
            return (hits[0],"relational_semantics_selection",trace,str(want).lower()) if len(hits)==1 else None
    except (ValueError,TypeError,KeyError,RecursionError,OverflowError):return None
