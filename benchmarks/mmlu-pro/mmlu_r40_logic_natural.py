# SPDX-License-Identifier: Apache-2.0
"""Complete countermodel reasoning for ordinary quantified class statements.

All premises and choices must parse into the same monadic Boolean language.
No lexical scoring, closed-world assumption or candidate identity is used.
Universal classes do not imply existence. Each existential must have a
witness type satisfying every universal constraint.
"""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class F:
    op: str
    args: tuple

@dataclass(frozen=True)
class Claim:
    existential: bool
    condition: F

_ARTICLE=re.compile(r"^(?:a|an|the) ")
_UNBOUND=re.compile(r"\b(?:if|unless|because|except|usually|sometimes|often|may|might|could|would|should|must|can|will|possible|probably|perhaps|only|not|none|no|some|all|any|every|each|such|who|which|that|and|or|but|either|neither|both|nor|always|never|was|were|is|are|has|have|had|do|does|did|certain|other|it|its|their|them|they|he|she|his|her|we|you|our|i)\b")
_PLURALS={"people":"person","men":"man","women":"woman","children":"child","mice":"mouse","geese":"goose","teeth":"tooth","feet":"foot","species":"species","series":"series","fish":"fish","sheep":"sheep","deer":"deer","bacteria":"bacterium","fungi":"fungus","nuclei":"nucleus","criteria":"criterion","data":"data"}

def norm(s):
    return " ".join(s.casefold().replace("’","'").replace("–","-").strip().rstrip("?.!").split())

def cls(s):
    s=_ARTICLE.sub("",norm(s))
    if not re.fullmatch(r"[a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*){0,5}",s) or _UNBOUND.search(s):
        raise ValueError("unbound class")
    words=s.split();w=words[-1]
    if w in _PLURALS:words[-1]=_PLURALS[w]
    elif len(w)>4 and w.endswith("ies"):words[-1]=w[:-3]+"y"
    elif len(w)>4 and w.endswith(("ches","shes","xes","sses","zzes")):words[-1]=w[:-2]
    elif len(w)>3 and w.endswith("s") and not w.endswith(("ss","us","is","ics","ous","ness","less","as")):words[-1]=w[:-1]
    return F("atom",(" ".join(words),))
def neg(f):return f.args[0] if f.op=="not" else F("not",(f,))
def conj(*fs):return F("and",fs)
def disj(*fs):return F("or",fs)
def imp(a,b):return disj(neg(a),b)

def membership(s):
    s=norm(s)
    if s.startswith("not (") and s.endswith(")"):return neg(membership(s[5:-1]))
    if s.startswith("not "):
        if re.search(r"\b(?:and|or|but|nor)\b",s):raise ValueError("ambiguous negation")
        return neg(cls(s[4:]))
    if m:=re.fullmatch(r"either (.+?) or (.+?) but not both",s):
        a,b=map(cls,m.groups());return conj(disj(a,b),neg(conj(a,b)))
    if m:=re.fullmatch(r"neither (.+?) nor (.+)",s):return neg(disj(*map(cls,m.groups())))
    if m:=re.fullmatch(r"(?:both )?(.+?) but not (.+)",s):return conj(cls(m[1]),neg(cls(m[2])))
    if m:=re.fullmatch(r"both (.+?) and (.+)",s):return conj(*map(cls,m.groups()))
    if m:=re.fullmatch(r"(?:either )?(.+?) or (.+)",s):return disj(*map(cls,m.groups()))
    if m:=re.fullmatch(r"(.+?) and (.+)",s):return conj(*map(cls,m.groups()))
    return cls(s)

def statement(s):
    s=norm(s)
    if len(s)>400:raise ValueError("statement length")
    if m:=re.fullmatch(r"(all|every|each|some|no) (.+?) (?:that|which|who) (?:are|is) (.+?) (?:are|is) (.+)",s):
        q,a,b,c=m.groups();left=conj(cls(a),membership(b));right=membership(c)
    elif m:=re.fullmatch(r"(all|every|each|some|no) (.+?) (?:is|are) (.+)",s):
        q,a,c=m.groups();left=cls(a);right=membership(c)
    elif m:=re.fullmatch(r"not (?:all|every) (.+?) (?:is|are) (.+)",s):
        return Claim(True,conj(cls(m[1]),neg(membership(m[2]))))
    elif m:=re.fullmatch(r"only (.+?) (?:is|are) (.+)",s):
        return Claim(False,imp(cls(m[2]),cls(m[1])))
    elif m:=re.fullmatch(r"there (?:is|are|exists?|exist) (?:at least one |some |an? )(.+?) (?:that|which|who) (?:is|are) (.+)",s):
        return Claim(True,conj(membership(m[1]),membership(m[2])))
    elif m:=re.fullmatch(r"there (?:is|are|exists?|exist) no (.+)",s):
        return Claim(False,neg(membership(m[1])))
    elif m:=re.fullmatch(r"there (?:is|are|exists?|exist) (?:at least one |some |an? )(.+)",s):
        return Claim(True,membership(m[1]))
    else:raise ValueError("unconsumed proposition")
    if q=="some":return Claim(True,conj(left,right))
    return Claim(False,imp(left,neg(right) if q=="no" else right))

def complement(c):return Claim(not c.existential,neg(c.condition))
def atoms(f):return set(f.args) if f.op=="atom" else set().union(*(atoms(x) for x in f.args))

class Types:
    """Bit-parallel exhaustive model space (at most 4096 monadic types)."""
    def __init__(self,claims):
        symbols=sorted(set().union(*(atoms(c.condition) for c in claims)))
        if not 1<=len(symbols)<=12:raise ValueError("type budget")
        self.n=1<<len(symbols);self.mask=(1<<self.n)-1
        self.bits={name:sum(1<<i for i in range(self.n) if i&(1<<k)) for k,name in enumerate(symbols)}
        self.memo={}
    def eval(self,f):
        if f in self.memo:return self.memo[f]
        if f.op=="atom":val=self.bits[f.args[0]]
        elif f.op=="not":val=self.mask^self.eval(f.args[0])
        else:
            val=self.mask if f.op=="and" else 0
            for x in f.args:
                y=self.eval(x);val=val&y if f.op=="and" else val|y
        self.memo[f]=val
        return val
    def possible(self,clauses):
        allowed=self.mask
        for c in clauses:
            if not c.existential:allowed &= self.eval(c.condition)
        return bool(allowed) and all(allowed&self.eval(c.condition) for c in clauses if c.existential)

_QUERY=r"(?:which(?: one)?(?: of the following)?(?: (?:statement|conclusion|proposition))?|what conclusion) (?:necessarily )?(must follow|follows logically|logically follows|follows|is entailed|must be true|is necessarily true|must be false|cannot be true|could be true|may be true|could be false)"
def _premises_question(text):
    q=norm(text)
    m=re.fullmatch(r"(.+?)[.;:]\s*"+_QUERY,q)
    if not m:return None
    block=re.sub(r"^(?:given(?: the following)?(?: premises| statements| facts)?|premises|assumptions|statements|consider the following (?:statements|premises|facts))\s*:\s*","",m[1])
    if not block:return None
    rows=tuple(re.sub(r"^(?:\(?[0-9]+\)|[0-9]+:|premise [0-9]+:)\s*","",s.strip()) for s in re.split(r"\s*[.;]\s*",block))
    return (rows,m[2]) if 1<=len(rows)<=24 and all(rows) else None

def _validity(text,choices):
    q=norm(text)
    m=re.fullmatch(r"(?:is (?:the|this) argument (?:valid|deductively valid)\s*:\s*)?(?:premises|given)\s*:\s*(.+?)[.;]\s*(?:conclusion|therefore)\s*:?\s*(.+?)(?:[.;]\s*(?:is (?:the|this) argument valid|is the conclusion logically entailed))?",q)
    if not m or not (q.startswith("is ") or re.search(r"[.;]\s*is ",q)):return None
    ps=tuple(statement(x) for x in re.split(r"\s*[.;]\s*",m[1]));c=statement(m[2])
    tab=Types((*ps,c))
    if not tab.possible(ps):return None
    valid=not tab.possible((*ps,complement(c)))
    labels={"yes","valid","deductively valid","the argument is valid","the conclusion is entailed"} if valid else {"no","invalid","deductively invalid","the argument is invalid","the conclusion is not entailed"}
    hits=[i for i,x in enumerate(choices) if norm(x) in labels]
    if len(hits)!=1:return None
    return hits[0],"r40_natural_class_argument_validity",f"satisfiable premises; all {tab.n} monadic types; countermodel={not valid}","valid" if valid else "invalid"

def infer(question,choices):
    if not isinstance(question,str) or len(question)>3000 or not 2<=len(choices)<=26 or any(not isinstance(c,str) or len(c)>400 for c in choices):return None
    try:
        parsed=_premises_question(question)
        if parsed is None:return _validity(question,choices)
        rows,mode=parsed;ps=tuple(map(statement,rows));cs=tuple(map(statement,choices))
        tab=Types((*ps,*cs))
        if not tab.possible(ps):return None
        hits=[]
        for i,c in enumerate(cs):
            if mode in ("could be true","may be true"):ok=tab.possible((*ps,c))
            elif mode=="could be false":ok=tab.possible((*ps,complement(c)))
            elif mode in ("must be false","cannot be true"):ok=not tab.possible((*ps,c))
            else:ok=not tab.possible((*ps,complement(c)))
            if ok:hits.append(i)
        if len(hits)!=1:return None
        return hits[0],"r40_natural_class_countermodels",f"{len(ps)} complete premises; {tab.n} Boolean types; {mode}; existence only from explicit witnesses",repr(cs[hits[0]])
    except (ValueError,TypeError,ArithmeticError,IndexError):return None
