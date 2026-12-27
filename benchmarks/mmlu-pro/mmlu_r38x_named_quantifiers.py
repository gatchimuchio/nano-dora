# SPDX-License-Identifier: Apache-2.0
"""Satisfiability of mixed monadic universal, existential and named facts.

Combine exact finite membership types with separately constrained named
individuals. Existential witnesses need not be named or distinct unless said;
this grammar does not assert distinctness, cardinality or closed universes.
Countermodels, rather than Horn materialization, handle contraposition,
disjunctive classes, exclusion and unknowns.
"""
from itertools import product
import re
from mmlu_model_support import clean
from mmlu_r31n_logic_ast import truth
from mmlu_r32n_logic_language import positions,enclosed

NAME=r"[a-z][a-z0-9'-]{0,30}"
TERM=r"[a-z][a-z0-9'-]*(?: [a-z][a-z0-9'-]*){0,3}"
CLASS=r"(?:objects?|people|persons?|items?|entities|individuals|cases?|members?|patients?|students?|employees?|participants?|samples?|records?|systems?)"

def term(s):
    s=s.strip()
    if not re.fullmatch(TERM,s) or set(s.split())&{"a","an","the","any","all","every","some","no","none","and","or","not","if","then","unless","only","either","both","neither","nor","is","are","has","have"}:return None
    return s

def parse_prop(s,depth=0):
    if depth>8:return None
    s=s.strip()
    while enclosed(s):s=s[1:-1].strip()
    if s.startswith("both "):s=s[5:]
    xor=s.endswith(" but not both")
    if xor:s=s[:-13].strip().rstrip(",")
    if s.startswith("either "):s=s[7:]
    if s.startswith("neither "):
        s=s[8:];p=positions(s," nor ")
        if len(p)!=1:return None
        a,b=parse_prop(s[:p[0]],depth+1),parse_prop(s[p[0]+5:],depth+1)
        return ("and",("not",a),("not",b)) if a and b else None
    a,o=positions(s," and "),positions(s," or ")
    if a and o or xor and len(o)!=1:return None
    ps=a or o
    if ps:
        sep=" and " if a else " or ";op="and" if a else "xor" if xor else "or"
        parts=[];i=0
        for j in ps:parts.append(s[i:j]);i=j+len(sep)
        parts.append(s[i:])
        xs=[parse_prop(x,depth+1) for x in parts]
        if None in xs:return None
        r=xs[0]
        for x in xs[1:]:r=(op,r,x)
        return r
    if s.startswith("not "):
        p=parse_prop(s[4:],depth+1)
        return ("not",p) if p else None
    p=term(s)
    return ("var",p) if p else None

def statement(s):
    s=s.strip()
    # Named assertions are deliberately distinct from quantified class forms.
    p=re.fullmatch(rf"(?:individual |person |object |case )?({NAME}) (?:is|has the property of) (.+)",s)
    if p and p[1] not in ("all","some","none","no","every","it","they","someone","something","anything","anyone","everyone"):
        f=parse_prop(p[2]);return ("named",p[1],f) if f else None
    p=re.fullmatch(rf"(all|every|each|some|no) (.+?) {CLASS} (?:are|is) (.+)",s)
    if p:
        a,b=parse_prop(p[2]),parse_prop(p[3])
        if a is None or b is None:return None
        if p[1]=="no":b=("not",b)
        if p[1]=="some":return ("exists",None,("and",a,b))
        return ("forall",None,("imp",a,b))
    p=re.fullmatch(rf"(all|every|each|some|no) {CLASS} (?:are|is) (.+)",s)
    if p:
        f=parse_prop(p[2])
        if f is None:return None
        return ("exists" if p[1]=="some" else "forall",None,("not",f) if p[1]=="no" else f)
    p=re.fullmatch(rf"(?:if an? {CLASS}|if (?:a|an) {CLASS}) is (.+?),? then (?:it|that {CLASS}) is (.+)",s)
    if p:
        a,b=parse_prop(p[1]),parse_prop(p[2])
        return ("forall",None,("imp",a,b)) if a and b else None
    p=re.fullmatch(rf"a {CLASS} is (.+) if and only if (?:it is )?(.+)",s)
    if p:
        a,b=parse_prop(p[1]),parse_prop(p[2])
        return ("forall",None,("iff",a,b)) if a and b else None
    return None

def negate(st):
    q,n,f=st
    return ({"forall":"exists","exists":"forall","named":"named"}[q],n,("not",f))

def vars_of(t):
    if t[0]=="var":return {t[1]}
    return set().union(*(vars_of(x) for x in t[1:]))

def consistent(sts):
    preds=sorted(set().union(*(vars_of(f) for _,_,f in sts)))
    if not 1<=len(preds)<=12:raise ValueError("type space")
    uni=[f for q,n,f in sts if q=="forall"]
    allowed=[]
    for bits in product((False,True),repeat=len(preds)):
        w=dict(zip(preds,bits))
        if all(truth(f,w) for f in uni):allowed.append(w)
    if not allowed:return False
    for q,n,f in sts:
        if q=="exists" and not any(truth(f,w) for w in allowed):return False
    names={n for q,n,f in sts if q=="named"}
    if len(names)>20:raise ValueError("individuals")
    for n in names:
        fs=[f for q,k,f in sts if q=="named" and k==n]
        if not any(all(truth(f,w) for f in fs) for w in allowed):return False
    return True

def infer(q,choices):
    q=clean(q)
    if len(q)>3000:return None
    m=re.fullmatch(r"(?:premises|facts|assumptions|given(?: the following)? premises)\s*:\s*(.+)[.;]\s*which(?: of the following)?(?: (?:statement|conclusion|proposition))? (must be true|must follow|follows logically|must be false|cannot be true|could be true|is possible)",q)
    if not m:return None
    rows=tuple(statement(s) for s in re.split(r"\s*[.;]\s*",m[1]))
    cs=tuple(statement(clean(c)) for c in choices)
    if not 1<=len(rows)<=20 or None in rows or None in cs:return None
    # Only activate for mixed named/quantified or general composite quantified
    # clauses. The established pure propositional/categorical solver keeps priority.
    if not any(t[0]!="named" for t in rows):return None
    try:
        if not consistent(rows):return None
        hits=[]
        for i,c in enumerate(cs):
            if m[2] in ("could be true","is possible"):valid=consistent((*rows,c))
            elif m[2] in ("cannot be true","must be false"):valid=not consistent((*rows,c))
            else:valid=not consistent((*rows,negate(c)))
            if valid:hits.append(i)
        if len(hits)==1:return hits[0],"r38_named_quantified_countermodel",f"finite unary membership type satisfiability; named individuals retain identity; {m[2]}",repr(cs[hits[0]])
    except (ValueError,TypeError,ArithmeticError):return None
