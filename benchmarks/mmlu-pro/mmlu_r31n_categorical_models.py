# SPDX-License-Identifier: Apache-2.0
"""Finite type-model reasoning for explicitly quantified monadic predicates."""
from itertools import product
import re
from mmlu_model_support import clean
P=r"[a-z][a-z0-9_]{0,20}"
def parse(s):
    m=re.fullmatch(rf"(all|no|some) ({P}) (?:are|is) (not )?({P})",s.strip())
    if not m:return None
    a,b,c,d=m.groups()
    if a=="no" and c:return None
    return a=="some",b,d,a=="no" or bool(c)
def negate(stmt):
    e,a,b,n=stmt
    return not e,a,b,not n
def models(statements):
    names=sorted({x for _,a,b,_ in statements for x in (a,b)})
    if not names or len(names)>10:raise ValueError("bounded universe")
    positions={n:i for i,n in enumerate(names)}
    def witness(z,s):return z[positions[s[1]]] and (z[positions[s[2]]]!=s[3])
    universals=[(False,a,b,not neg) for e,a,b,neg in statements if not e]
    existentials=[s for s in statements if s[0]]
    types=[z for z in product((False,True),repeat=len(names)) if not any(witness(z,s) for s in universals)]
    return bool(types) and all(any(witness(z,s) for z in types) for s in existentials)
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:given(?: the following)? premises|premises|assumptions|given)\s*:\s*(.+?)[.]\s*which(?: of the following)?(?: (?:statement|conclusion|proposition))? (must follow|follows logically|is entailed|must be true|must be false|could be true|cannot be true)",q)
    if not m:return None
    ss=tuple(parse(s) for s in re.split(r"\s*[;,]\s*",m[1]))
    cs=tuple(parse(c) for c in map(clean,choices))
    if not 1<=len(ss)<=16 or None in ss or None in cs:return None
    try:
        if not models(ss):return None
        hits=[]
        for i,c in enumerate(cs):
            mode=m[2]
            if mode=="could be true":ok=models((*ss,c))
            elif mode in ("cannot be true","must be false"):ok=not models((*ss,c))
            else:ok=not models((*ss,negate(c)))
            if ok:hits.append(i)
    except ValueError:return None
    if len(hits)==1:return hits[0],"r31_categorical_type_model",f"premises satisfiable; {m[2]} by bounded complete monadic types",repr(cs[hits[0]])
    return None
