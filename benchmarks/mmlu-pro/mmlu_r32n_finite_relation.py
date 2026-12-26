# SPDX-License-Identifier: Apache-2.0
"""Exact ordered-pair relation properties on a declared finite universe."""
import re
from mmlu_model_support import clean,result
from mmlu_r32n_set_language import literal,E
PAIR=rf"\(\s*({E})\s*,\s*({E})\s*\)"
def relation(s):
    if s.strip()=="{}":return frozenset()
    m=re.fullmatch(rf"\{{\s*({PAIR}(?:\s*,\s*{PAIR})*)\s*\}}",s.strip())
    if not m:return None
    xs=re.findall(PAIR,m[1])
    if len(xs)>256 or len(set(xs))!=len(xs):return None
    return frozenset(xs)
def properties(u,r):
    refl=all((x,x) in r for x in u);irrefl=all((x,x) not in r for x in u)
    sym=all((b,a) in r for a,b in r);antisym=all(a==b or (b,a) not in r for a,b in r)
    trans=all((a,d) in r for a,b in r for c,d in r if b==c)
    f=all(sum(a==x for a,b in r)==1 for x in u);inj=all(sum(b==x for a,b in r)<=1 for x in u);surj=all(any(b==x for a,b in r) for x in u)
    return {"reflexive":refl,"irreflexive":irrefl,"symmetric":sym,"antisymmetric":antisym,"asymmetric":irrefl and antisym,"transitive":trans,
            "an equivalence relation":refl and sym and trans,"a partial order":refl and antisym and trans,
            "a strict partial order":irrefl and trans,"a function":f,"an injective function":f and inj,
            "a surjective function":f and surj,"a bijective function":f and inj and surj}
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:on (?:the )?set|given (?:the )?set|given)\s*(?:u\s*=\s*)?(\{[^{}]*\})\s*[;,]\s*(?:the )?relation (?:r\s*=\s*)?(\{[^{}]*\})[.;]\s*(.+)",q)
    if not m:return None
    u,r=literal(m[1]),relation(m[2]);t=m[3]
    if not u or r is None or not {x for p in r for x in p}<=u or len(u)>20:return None
    if t in ("what is the cardinality of r","how many ordered pairs are in r"):
        return result("r32_finite_relation_count","explicit ordered-pair set",len(r),choices)
    x=re.fullmatch(r"(?:what is|find) (?:the )?(domain|range|inverse|converse|composition r composed with itself|r composed with r)(?: of r)?",t)
    if x:
        if x[1]=="domain":v={a for a,b in r};fn=literal
        elif x[1]=="range":v={b for a,b in r};fn=literal
        elif x[1] in ("inverse","converse"):v={(b,a) for a,b in r};fn=relation
        else:v={(a,d) for a,b in r for c,d in r if b==c};fn=relation
        hits=[i for i,c in enumerate(choices) if fn(clean(c))==v]
        if len(hits)==1:return hits[0],"r32_finite_relation_projection",x[1],repr(sorted(v))
    x=re.fullmatch(r"which(?: of the following)?(?: (?:property|description|classification))? (?:is|are) (true|false|correct|incorrect)(?: (?:of|about|for) (?:relation )?r)?",t)
    if not x:return None
    props=properties(u,r);rows=[props.get(clean(c)) for c in choices]
    if None in rows:return None
    want=x[1] in ("true","correct");hits=[i for i,v in enumerate(rows) if v==want]
    if len(hits)==1:return hits[0],"r32_finite_relation_property",repr(props),clean(choices[hits[0]])
    return None
