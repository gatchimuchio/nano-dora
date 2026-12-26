# SPDX-License-Identifier: Apache-2.0
"""Allen relation composition by exhaustive endpoint-order enumeration."""
import re,itertools
from functools import lru_cache
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import relation,REL
from mmlu_model_support import clean,result
@lru_cache(maxsize=169)
def compose(r,s):
    intervals=tuple(itertools.combinations(range(6),2));out=set()
    for a,b,c in itertools.product(intervals,repeat=3):
        if relation(a,b)==r and relation(b,c)==s:out.add(relation(a,c))
    return frozenset(out)
@guarded
def infer(q,choices):
    m=re.fullmatch(r"allen composition: a (.+?) b; b (.+?) c\. (.+)",clean(q))
    if not m or m[1] not in REL or m[2] not in REL:return None
    v=compose(m[1],m[2]);tr="enumerate all order/equality patterns of six endpoints on six ranks"
    if m[3]=="how many distinct relations of a to c are possible":return result("r36_interval_composition_count",tr,len(v),choices)
    if m[3]=="which relation must hold from a to c" and len(v)==1:
        hits=[i for i,c in enumerate(choices) if clean(c) in v]
        if len(hits)==1:return hits[0],"r36_interval_composition_necessary",tr,clean(choices[hits[0]])
    if m[3]=="which relation from a to c is possible":
        hits=[i for i,c in enumerate(choices) if clean(c) in v]
        if len(hits)==1:return hits[0],"r36_interval_composition_possible",tr,clean(choices[hits[0]])
