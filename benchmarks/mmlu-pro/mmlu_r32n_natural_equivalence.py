# SPDX-License-Identifier: Apache-2.0
"""Complete logical equivalence or negation between compositional statements."""
import re
from mmlu_model_support import clean
from mmlu_r32n_logic_language import parse,truth,worlds
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"which(?: of the following)?(?: (?:statement|proposition|claim))? is (?:logically )?(equivalent to|the logical negation of|inconsistent with)[: ]+(.+)",q)
    if not m:return None
    a=parse(m[2]);cs=tuple(parse(c) for c in choices)
    if a is None or None in cs or a[0] in ("var","const"):return None
    try:ws=worlds((a,*cs))
    except ValueError:return None
    av=[truth(a,w) for w in ws];hits=[]
    for i,c in enumerate(cs):
        bv=[truth(c,w) for w in ws]
        if m[1]=="equivalent to":ok=av==bv
        elif m[1]=="the logical negation of":ok=all(x!=y for x,y in zip(av,bv))
        else:ok=not any(x and y for x,y in zip(av,bv))
        if ok:hits.append(i)
    if len(hits)==1:return hits[0],"r32_prose_logical_equivalence",f"{m[1]} across {len(ws)} complete valuations",repr(cs[hits[0]])
    return None
