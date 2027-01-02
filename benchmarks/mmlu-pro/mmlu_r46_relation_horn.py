# SPDX-License-Identifier: Apache-2.0
"""Deterministic finite relational implication, with explicitly negated facts.

This is a general n-ary relation engine, not a checklist of benchmark
patterns. Its input includes a finite distinct entity domain, relations,
and range-restricted implication premises. Unknown is not false. Strong
negative facts are not negation-as-failure. Conflicting closure abstains.
"""
from dataclasses import dataclass
from collections import defaultdict
import itertools
import re

ID=r"[a-z][a-z0-9_]{0,23}"
TERM=r"\??"+ID
LITERAL_RE=re.compile(r"(?:not\s+)?"+ID+r"\(\s*"+TERM+r"(?:\s*,\s*"+TERM+r"){0,3}\s*\)",re.I)
MAX_ENTITIES=64
MAX_FACTS=12000
MAX_RULES=96
MAX_STEPS=250000
MAX_ROUNDS=128

@dataclass(frozen=True,order=True)
class Atom:
    predicate:str
    terms:tuple
    positive:bool=True
    @property
    def key(self):return self.predicate,len(self.terms),self.positive
    def text(self):return ("" if self.positive else "not ")+self.predicate+"("+",".join(self.terms)+")"
    def negate(self):return Atom(self.predicate,self.terms,not self.positive)
    def vars(self):return frozenset(x for x in self.terms if x.startswith("?"))

@dataclass(frozen=True)
class Rule:
    body:tuple
    head:Atom

def parse_atom(s):
    s=s.strip().casefold()
    if not LITERAL_RE.fullmatch(s):raise ValueError("literal")
    positive=not s.startswith("not ")
    if not positive:s=s[4:]
    n,t=s.split("(",1)
    return Atom(n,tuple(x.strip() for x in t[:-1].split(",")),positive)

def split_atoms(s):
    """Split explicit conjunctions; commas within argument lists are retained."""
    pieces=re.split(r"\s+and\s+",s.strip(),flags=re.I)
    if not 1<=len(pieces)<=8:raise ValueError("conjunction size")
    return tuple(parse_atom(x) for x in pieces)

def unify(atom,ground,env):
    if atom.key!=ground.key:return None
    env=dict(env)
    for a,b in zip(atom.terms,ground.terms):
        if a.startswith("?"):
            if a in env and env[a]!=b:return None
            env[a]=b
        elif a!=b:return None
    return env

def substitute(atom,env):
    return Atom(atom.predicate,tuple(env[x] if x.startswith("?") else x for x in atom.terms),atom.positive)

def predicate_atom(name,arity=2,terms=None,positive=True):
    return Atom(name,terms if terms else tuple("?"+x for x in "xyzw"[:arity]),positive)

def validate_rule(rule,domain):
    vs=frozenset().union(*(a.vars() for a in rule.body))
    if not rule.body or len(vs)>8 or not rule.head.vars()<=vs:raise ValueError("unsafe rule")
    for a in (*rule.body,rule.head):
        if any(t not in domain for t in a.terms if not t.startswith("?")):raise ValueError("unknown constant")

def closure(domain,facts,rules,properties):
    domain=frozenset(domain)
    arities={}
    for a in itertools.chain(facts,*( (*r.body,r.head) for r in rules)):
        if a.predicate in arities and arities[a.predicate]!=len(a.terms):raise ValueError("arity conflict")
        arities[a.predicate]=len(a.terms)
    for prop,p in properties:
        if p in arities and arities[p]!=2:raise ValueError("binary relation property")
        arities[p]=2
    for a in facts:
        if a.vars() or not set(a.terms)<=domain:raise ValueError("invalid ground fact")
    for r in rules:validate_rule(r,domain)
    kb=set();index=defaultdict(set);proof={}
    def put(a,w):
        if a not in kb:
            if a.negate() in kb:raise ValueError("inconsistent facts")
            if len(kb)>=MAX_FACTS:raise ValueError("fact budget")
            kb.add(a);index[a.key].add(a);proof[a]=w
            return True
        return False
    for a in sorted(facts):put(a,("observed",))
    for prop,p in properties:
        if prop=="reflexive":
            for x in sorted(domain):put(Atom(p,(x,x)),("declared reflexive relation",p))
    work=0
    for _ in range(MAX_ROUNDS):
        changes=False
        for i,r in enumerate(rules):
            # Positive and strong-negative antecedents are both indexed.
            # Join in increasing relation cardinality; use stable order.
            body=sorted(r.body,key=lambda a:(len(index[a.key]),a))
            def join(pos,env,used):
                nonlocal work
                if pos==len(body):
                    yield substitute(r.head,env),tuple(used)
                    return
                a=body[pos]
                for f in sorted(index[a.key]):
                    work+=1
                    if work>MAX_STEPS:raise ValueError("join budget")
                    m=unify(a,f,env)
                    if m is not None:yield from join(pos+1,m,(*used,f))
            # Materialize a bounded addition batch so the join's index
            # cannot be mutated by its own recursion.
            additions={}
            for h,w in join(0,{},()):
                if h not in kb:
                    additions.setdefault(h,w)
                    if len(additions)>MAX_FACTS:raise ValueError("addition budget")
            for h,w in sorted(additions.items()):
                changes|=put(h,("rule",i,*w))
        if not changes:break
    else:raise ValueError("fixed point budget")
    for prop,p in properties:
        positive=index[(p,2,True)]
        if prop=="functional":
            if len({a.terms[0] for a in positive})!=len(positive):raise ValueError("functional conflict")
        elif prop=="inverse functional":
            if len({a.terms[1] for a in positive})!=len(positive):raise ValueError("inverse functionality conflict")
        elif prop=="irreflexive":
            if any(a.terms[0]==a.terms[1] for a in positive):raise ValueError("irreflexive conflict")
        elif prop=="asymmetric":
            if any(Atom(p,a.terms[::-1],True) in kb for a in positive):raise ValueError("asymmetric conflict")
    return kb,proof,arities

def infer_property(predicate,prop,domain):
    a=Atom(predicate,("?x","?y"))
    if prop=="symmetric":return (Rule((a,),Atom(predicate,("?y","?x"))),)
    if prop=="transitive":return (Rule((a,Atom(predicate,("?y","?z"))),Atom(predicate,("?x","?z"))),)
    if prop=="reflexive":return ()
    if prop in ("functional","inverse functional","irreflexive","asymmetric"):return ()
    raise ValueError("relation property")

def parse(question):
    q=question.strip().rstrip("?.").casefold()
    parts=[x.strip() for x in re.split(r"\.(?=\s+[a-z])|;\s+|\n+",q) if x.strip()]
    if not 3<=len(parts)<=225:return None
    m=re.fullmatch(r"(?:the (?:complete )?domain (?:is|consists of)|(?:the )?entities are|(?:the )?distinct entities are) (.+)",parts[0])
    if not m:return None
    names=re.split(r",\s*|\s+and\s+",m[1])
    if not 1<=len(names)<=MAX_ENTITIES or len(set(names))!=len(names) or any(not re.fullmatch(ID,x) for x in names):return None
    domain=frozenset(names);facts=set();rules=[];properties=[]
    for p in parts[1:-1]:
        if m:=re.fullmatch(r"(?:rule:\s*|rule )?if (.+) then (.+)",p):
            rules.append(Rule(split_atoms(m[1]),parse_atom(m[2])))
        elif m:=re.fullmatch(r"(?:fact:\s*|given )?(.+)",p):
            x=m[1]
            if LITERAL_RE.fullmatch(x):facts.add(parse_atom(x));continue
            if re.fullmatch(r"("+ID+r") is (?:a|an) ("+ID+r")",x):
                a,b=re.fullmatch(r"("+ID+r") is (?:a|an) ("+ID+r")",x).groups()
                if a not in domain:return None
                facts.add(Atom(b,(a,)));continue
            if re.fullmatch(r"("+ID+r") is not (?:a|an) ("+ID+r")",x):
                a,b=re.fullmatch(r"("+ID+r") is not (?:a|an) ("+ID+r")",x).groups()
                if a not in domain:return None
                facts.add(Atom(b,(a,),False));continue
            if z:=re.fullmatch(r"all ("+ID+r") are ("+ID+r")",x):
                rules.append(Rule((Atom(z[1],("?x",)),),Atom(z[2],("?x",))));continue
            if z:=re.fullmatch(r"no ("+ID+r") are ("+ID+r")",x):
                rules.append(Rule((Atom(z[1],("?x",)),),Atom(z[2],("?x",),False)));continue
            if z:=re.fullmatch(r"relation ("+ID+r") is (symmetric|transitive|reflexive|functional|inverse functional|irreflexive|asymmetric)",x):
                k,prop=z.groups()
                rules.extend(infer_property(k,prop,domain))
                properties.append((prop,k));continue
            if z:=re.fullmatch(r"relation ("+ID+r") is (?:the )?inverse of relation ("+ID+r")",x):
                a,b=z.groups()
                rules.extend((Rule((Atom(a,("?x","?y")),),Atom(b,("?y","?x"))),
                              Rule((Atom(b,("?x","?y")),),Atom(a,("?y","?x")))))
                continue
            if z:=re.fullmatch(r"("+ID+r") (does not have|has) relation ("+ID+r") to ("+ID+r")",x):
                a,pol,pred,b=z.groups();facts.add(Atom(pred,(a,b),pol=="has"));continue
            if z:=re.fullmatch(r"relation ("+ID+r") contains (.+)",x):
                pred,tuples=z.groups();tuples=tuples.strip()
                if not re.fullmatch(r"\("+ID+r"(?:\s*,\s*"+ID+r"){0,3}\)(?:\s*,\s*\("+ID+r"(?:\s*,\s*"+ID+r"){0,3}\))*",tuples):
                    return None
                facts.update(parse_atom(pred+y) for y in re.findall(r"\([^()]+\)",tuples));continue
            return None
        if len(rules)>MAX_RULES or len(facts)>512:return None
    if len(rules)>MAX_RULES or len(facts)>512:return None
    return domain,facts,tuple(rules),tuple(properties),parts[-1]

def answer(query,kb,arity,domain):
    q=query.strip()
    atom=None;mode=""
    if m:=re.fullmatch(r"(?:is|can we conclude|does it follow that) (.+?)(?: entailed| true| logically valid)?",q):
        atom=parse_atom(m[1]);mode="truth"
    elif m:=re.fullmatch(r"(?:what is|determine) the (?:logical )?status of (.+)",q):
        atom=parse_atom(m[1]);mode="status"
    if atom is not None:
        if atom.vars() or not set(atom.terms)<=domain or arity.get(atom.predicate,len(atom.terms))!=len(atom.terms):raise ValueError("ill-formed goal")
        status="entailed" if atom in kb else "contradicted" if atom.negate() in kb else "undetermined"
        return ("truth" if mode=="truth" else "status",status,(atom,))
    if m:=re.fullmatch(r"(?:which (?:of the following )?statement|which (?:of the following )?literal) (?:follows|is entailed|is contradicted|is undetermined)",q):
        mode="entailed" if m[0].endswith(("follows","entailed")) else "contradicted" if m[0].endswith("contradicted") else "undetermined"
        return ("statement_"+mode,mode,())
    if m:=re.fullmatch(r"(?:which|what) (?:entity|tuple) (?:satisfies|is proven to satisfy) (.+)",q):
        a=parse_atom(m[1]);mode="unique"
    elif m:=re.fullmatch(r"(?:what is the number of|how many) (?:entities|tuples) (?:are proven to satisfy|satisfy provably) (.+)",q):
        a=parse_atom(m[1]);mode="count"
    elif m:=re.fullmatch(r"(?:what are|which are) the (?:provable )?(?:entities|tuples) satisfying (.+)",q):
        a=parse_atom(m[1]);mode="all"
    else:return None
    if not a.vars() or any(t not in domain for t in a.terms if not t.startswith("?")) or arity.get(a.predicate,len(a.terms))!=len(a.terms):
        raise ValueError("query domain")
    order=tuple(dict.fromkeys(t for t in a.terms if t.startswith("?")))
    hits=set();w=[]
    for f in sorted(kb):
        if f.key!=a.key:continue
        if (env:=unify(a,f,{})) is not None:
            hits.add(tuple(env[v] for v in order));w.append(f)
    hits=tuple(sorted(hits))
    if mode=="unique":
        if len(hits)!=1:return None
        return "unique_witness",hits[0],tuple(w)
    if mode=="count":return "count_witnesses",len(hits),tuple(w)
    return "all_witnesses",hits,tuple(w)

def render(x):
    if isinstance(x,tuple):return "("+",".join(render(v) for v in x)+")"
    return str(x)

def matches(c,rule,value,kb,arity,domain):
    c=c.strip().casefold()
    if rule.startswith("statement_"):
        a=parse_atom(c)
        if a.vars() or not set(a.terms)<=domain or arity.get(a.predicate,len(a.terms))!=len(a.terms):return False
        status="entailed" if a in kb else "contradicted" if a.negate() in kb else "undetermined"
        return status==value
    if rule=="truth":
        words={"entailed":{"yes","true","entailed","follows"},"contradicted":{"no","false","contradicted"},"undetermined":{"unknown","undetermined","cannot determine","not established"}}
        return c in words[value]
    if rule=="status":return c in (value,"unknown" if value=="undetermined" else value)
    if rule=="count_witnesses":return c==str(value)
    if rule=="unique_witness":
        if len(value)==1:return c.strip("()[]{} ")==value[0]
        return re.sub(r"\s+","",c).strip("[]{}()")==",".join(value)
    if rule=="all_witnesses":
        if not value:return c in ("{}","[]","()","none")
        if len(value[0])==1:
            items=c.strip("()[]{} ").split(",")
            return len(items)==len(value) and {x.strip() for x in items}=={x[0] for x in value}
        items=re.findall(r"\(([^()]+)\)",c)
        if not re.fullmatch(r"[\[\{]\s*\([^()]+\)(?:\s*,\s*\([^()]+\))*\s*[\]\}]",c):return False
        got={tuple(y.strip() for y in x.split(",")) for x in items}
        return len(items)==len(value) and got==set(value)
    return False

def infer(question,choices,*,numeric_only=False):
    if not isinstance(question,str) or not 15<=len(question)<=16000 or not isinstance(choices,(tuple,list)) or not 2<=len(choices)<=26 or any(not isinstance(c,str) or not 1<=len(c)<=600 for c in choices):return None
    if not re.match(r"^(?:the (?:complete )?domain|(?:the )?entities are|(?:the )?distinct entities are)\b",question.strip(),re.I):return None
    try:
        data=parse(question)
        if data is None:return None
        domain,facts,rules,properties,q=data
        kb,proof,arity=closure(domain,facts,rules,properties)
        result=answer(q,kb,arity,domain)
        if result is None:return None
        rule,value,witness=result
        if numeric_only and rule!="count_witnesses":return None
        hits=[]
        for i,c in enumerate(choices):
            try:
                if matches(c,rule,value,kb,arity,domain):hits.append(i)
            except (ValueError,TypeError,KeyError):continue
        if len(hits)!=1:return None
        # The proof records the matched literal only after the closure;
        # choices cannot supply any premises. Trace all needed antecedents.
        if rule.startswith("statement_"):
            a=parse_atom(choices[hits[0]])
            witness=(a if a in kb else a.negate(),) if value!="undetermined" else ()
        needed={};todo=list(witness)
        while todo:
            a=todo.pop()
            if a.text() in needed:continue
            if a not in proof:
                if a.negate() in proof:todo.append(a.negate())
                continue
            w=proof[a];needed[a.text()]=tuple(x.text() if isinstance(x,Atom) else x for x in w)
            todo.extend(x for x in w if isinstance(x,Atom))
        trace="domain="+repr(tuple(sorted(domain)))+"; closure_size="+str(len(kb))+"; conclusion="+render(value)+"; proof="+repr(tuple(sorted(needed.items())))
        return hits[0],"r46_relation_"+rule,trace,render(value)
    except (ArithmeticError,ValueError,TypeError,IndexError,KeyError,RecursionError,re.error):
        return None
