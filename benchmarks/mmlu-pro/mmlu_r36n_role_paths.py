# SPDX-License-Identifier: Apache-2.0
"""Nested typed role composition, with explicit direction and fixed subjects."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
BLOCK=r"\b(?:not|except|never|least|incorrect|false|unless|maybe|rather than)\b"
def resolve_phrase(g,s,depth=0):
    if depth>5:return ()
    s=s.strip()
    n=g.known(s)
    if n:return ((n,),)
    m=re.fullmatch(rf"(?:the )?({R}) (?:of|for) (.+)",s)
    if m:
        r=ROLES[m[1]];rs=resolve_phrase(g,m[2],depth+1)
        if len({p[-1] for p in rs})!=1:return ()
        return tuple(sorted({(*p,v) for p in rs for v in g.step(p[-1],r) if v not in p}))
    m=re.fullmatch(rf"(?:the )?{KIND} (?:that|which) ({V}) (.+)",s)
    if m:
        rs=resolve_phrase(g,m[2],depth+1)
        r=VERBS[m[1]]
        return tuple(sorted({(*p,v) for p in rs for v in g.step(p[-1],r,True) if v not in p}))
    m=re.fullmatch(rf"(?:the )?(?:country|region|city|continent|place) (?:in which|where) (.+?) (?:is|was|are|were) (?:located|situated|found)",s)
    if m:
        rs=resolve_phrase(g,m[1],depth+1)
        if len({p[-1] for p in rs})!=1:return ()
        return tuple(sorted({(*p,v) for p in rs for v in g.step(p[-1],"location") if v not in p}))
    # A literal can be the argument of an inverse relation (not an asserted node).
    if re.fullmatch(r"[a-z0-9][a-z0-9 .'-]{0,100}",s) and not re.search(r"\b(?:of|for|which|that|and|or)\b",s):
        return ((term(s),),)
    return ()
def infer(q,choices):
    q=clean(q)
    if len(q)>800 or re.search(BLOCK,q):return None
    m=re.fullmatch(rf"{WH}(?: (?:city|country|entity|value|name))? (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",q)
    if not m:return None
    g=kb();r=ROLES[m[1]];paths=resolve_phrase(g,m[2])
    if not paths or len(paths)>64:return None
    # A definite nested description must bind one subject; literal role
    # results that are not graph subjects cannot acquire invented edges.
    ns={p[-1] for p in paths}
    if len(ns)!=1 or not any(len(p)>1 for p in paths):return None
    n=next(iter(ns));vs=g.step(n,r)
    i=g.select_values(choices,vs,r)
    if i is not None:return i,"r36_nested_typed_role_path",repr((paths,r,vs)),term(choices[i])
    return None
