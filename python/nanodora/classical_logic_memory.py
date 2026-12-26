# SPDX-License-Identifier: Apache-2.0
"""Bounded classical entailment of explicit ground premises, via countermodels."""
from dataclasses import dataclass
import re
from .evidence_frames import Witness

@dataclass(frozen=True)
class Formula:
    op:str
    args:tuple

@dataclass(frozen=True)
class Premise:
    expr:Formula
    witness:Witness

@dataclass(frozen=True)
class Request:
    candidates:tuple[Formula,...]
    premises:tuple[Premise,...]

_ASK=re.compile(r"^(?:which(?: of (?:the following|these))? (?:statement|conclusion|claim|proposition)(?: (?:necessarily|logically))? (?:follows(?: from (?:the )?(?:premises|facts|statements|rules))?|must be true|is necessarily true|is entailed(?: by (?:the )?premises)?|is true)|what (?:follows|can be concluded)(?: from (?:the )?premises)?)\??$",re.I)
_BLOCK=re.compile(r"\b(?:may|might|usually|sometimes|approximately|probably|allegedly|according to|fictional|hypothetical|rather than|except|not necessarily|despite|although|even if)\b",re.I)

def _split(text,pattern):
    level=0; starts=[]; last=0
    for m in pattern.finditer(text):
        for c in text[last:m.start()]:
            if c=="(": level+=1
            elif c==")": level-=1
            if level<0:return None
        if level==0: starts.append((m.start(),m.end()))
        last=m.end()
    for c in text[last:]:
        if c=="(":level+=1
        elif c==")":level-=1
        if level<0:return None
    if level:return None
    parts=[];last=0
    for a,b in starts:
        parts.append(text[last:a].strip());last=b
    parts.append(text[last:].strip())
    return parts

def _strip_outer(text):
    while text.startswith("(") and text.endswith(")"):
        level=0;enclosed=True
        for i,c in enumerate(text):
            if c=="(":level+=1
            elif c==")":level-=1
            if level<0:return ""
            if level==0 and i<len(text)-1:enclosed=False;break
        if not enclosed or level:break
        text=text[1:-1].strip()
    return text

def _node(op,*args):return Formula(op,tuple(args))
def neg(f):return f.args[0] if f.op=="not" else _node("not",f)

def expression(raw,depth=0):
    from .logic_memory import literal
    if not isinstance(raw,str) or depth>8 or len(raw)>700:return None
    s=_strip_outer(raw.strip().rstrip(".").strip())
    if not s or _BLOCK.search(s) or re.search(r'["“”!?;]',s):return None
    if m:=re.fullmatch(r"(?:it is (?:not true|false) that|not the case that) (.+)",s,re.I):
        a=expression(m[1],depth+1);return neg(a) if a else None
    if m:=re.fullmatch(r"if (.+?)(?:,\s*(?:then\s+)?|\s+then\s+)(.+)",s,re.I):
        a,b=(expression(x,depth+1) for x in m.groups())
        return _node("implies",a,b) if a and b else None
    for pattern,op in [(r"\s+(?:if and only if|iff)\s+","iff"),(r"\s+only if\s+","implies"),(r"\s+if\s+","reverse"),(r"\s+unless\s+","unless")]:
        parts=_split(s,re.compile(pattern,re.I))
        if parts is None:return None
        if len(parts)>1:
            if len(parts)!=2:return None
            a,b=(expression(x,depth+1) for x in parts)
            if not a or not b:return None
            if op=="reverse":return _node("implies",b,a)
            if op=="unless":return _node("implies",neg(b),a)
            return _node(op,a,b)
    xor=re.fullmatch(r"either (.+)\s*,?\s+but not both",s,re.I)
    if xor:
        parts=_split(xor[1],re.compile(r"\s+or\s+",re.I))
        if parts is None or len(parts)!=2:return None
        a,b=(expression(x.rstrip(","),depth+1) for x in parts)
        return _node("xor",a,b) if a and b else None
    if s.casefold().startswith("either "):s=s[7:]
    if m:=re.fullmatch(r"not both (.+)",s,re.I):
        parts=_split(m[1],re.compile(r"\s+and\s+",re.I))
        if parts is None or len(parts)!=2:return None
        a,b=(expression(x,depth+1) for x in parts)
        return neg(_node("and",a,b)) if a and b else None
    both=[]
    for op in ("and","or"):
        parts=_split(s,re.compile(r"\s+"+op+r"\s+",re.I))
        if parts is None:return None
        if len(parts)>1:both.append((op,parts))
    if both:
        if len(both)!=1:return None
        op,parts=both[0]
        if not 2<=len(parts)<=8:return None
        args=tuple(expression(x,depth+1) for x in parts)
        return _node(op,*args) if all(args) else None
    if re.search(r"\b(?:but|because|as well as|provided that|as long as|whereas)\b",s,re.I):return None
    p=literal(s)
    if not p or re.search(r"\b(?:is|are|has|have|can|does)\b",p.object):return None
    a=_node("atom",(p.subject,p.predicate,p.object))
    return a if p.positive else neg(a)

def parse_text(source,text,strict=True):
    if not isinstance(text,str) or len(text)>24000:return None
    parts=re.split(r"(?<=[.!?])\s+|[;\r\n]+",text.strip())
    rows=[]
    for raw in parts:
        if not raw.strip():continue
        s=re.sub(r"^(?:given|assume)\s+","",raw.strip(),flags=re.I)
        f=expression(s)
        if not f:
            if strict:return None
            continue
        rows.append(Premise(f,Witness(source,raw.strip())))
    return tuple(rows)

def request(question,choices):
    if not isinstance(question,str) or len(choices)<2 or len(question)>24000:return None
    parts=re.split(r"(?<=[.!?])\s+|[\r\n]+",question.strip())
    if not parts or not _ASK.fullmatch(parts[-1].strip()):return None
    premises=parse_text("question","\n".join(parts[:-1]))
    cs=tuple(expression(c) for c in choices)
    if premises is None or not all(cs) or len(set(cs))!=len(cs):return None
    return Request(cs,premises)

class _Limit(Exception):pass

class CNF:
    def __init__(self):
        self.ids={};self.clauses=[]
    def encode(self,f):
        if f.op=="not":return -self.encode(f.args[0])
        if f.op=="implies":return self.encode(_node("or",neg(f.args[0]),f.args[1]))
        if f.op in {"iff","xor"}:
            a,b=f.args
            g=_node("and",_node("implies",a,b),_node("implies",b,a))
            return self.encode(neg(g) if f.op=="xor" else g)
        if f in self.ids:return self.ids[f]
        if len(self.ids)>=96:raise _Limit()
        v=len(self.ids)+1;self.ids[f]=v
        if f.op=="atom":return v
        args=tuple(self.encode(a) for a in f.args)
        if f.op=="and":
            self.clauses.extend((-v,a) for a in args)
            self.clauses.append((v,*(-a for a in args)))
        elif f.op=="or":
            self.clauses.extend((v,-a) for a in args)
            self.clauses.append((-v,*args))
        else:raise ValueError("unsupported formula")
        if len(self.clauses)>600:raise _Limit()
        return v

def satisfiable(formulas):
    """True=countermodel exists, False=UNSAT, None=bounded search exhausted."""
    cnf=CNF()
    try:
        roots=[(cnf.encode(f),) for f in formulas]
        rules=tuple(frozenset(c) for c in (*cnf.clauses,*roots)
                    if not any(-x in c for x in c))
        budget=[20000]
        def solve(cs):
            budget[0]-=1
            if budget[0]<0:raise _Limit()
            while True:
                if not cs:return True
                if any(not c for c in cs):return False
                units={next(iter(c)) for c in cs if len(c)==1}
                if not units:break
                if any(-x in units for x in units):return False
                negative={-x for x in units}
                cs=tuple(c-negative for c in cs if not c&units)
            shortest=min(cs,key=lambda c:(len(c),tuple(sorted(c))))
            a=min(shortest,key=lambda x:(abs(x),x<0))
            return solve(tuple(c-{-a} for c in cs if a not in c)) or solve(tuple(c-{a} for c in cs if -a not in c))
        return solve(rules)
    except _Limit:return None

def select(req,rows=()):
    if req is None:return None
    ps=tuple(dict.fromkeys((*req.premises,*rows)))
    if not 1<=len(ps)<=80:return None
    premises=tuple(p.expr for p in ps)
    if satisfiable(premises) is not True:return None
    match=[]
    for i,c in enumerate(req.candidates):
        result=satisfiable((*premises,neg(c)))
        if result is None:return None
        if result is False:match.append(i)
    if len(match)!=1:return None
    i=match[0]
    use=list(ps)
    if len(use)<=20:
        for p in tuple(use):
            subset=[x for x in use if x!=p]
            if satisfiable((*[x.expr for x in subset],neg(req.candidates[i]))) is False:
                use=subset
    if not use:return None
    return i,tuple(sorted({x.witness for x in use}))
