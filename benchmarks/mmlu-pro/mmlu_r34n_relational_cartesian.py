# SPDX-License-Identifier: Apache-2.0
"""Cartesian product with disjoint column identity and explicit output order."""
from mmlu_r33n_relational_records import N,split,bind,bounded
from mmlu_model_support import result
import re
@bounded
def infer(q,choices):
    s=split(q)
    if not s:return None
    ts,t=s;m=re.fullmatch(rf"(?:return|find|count) (?:the )?cartesian product of ({N}) and ({N})",t)
    if not m or m[1] not in ts or m[2] not in ts:return None
    ac,ar=ts[m[1]];bc,br=ts[m[2]]
    if set(ac)&set(bc) or len(ar)*len(br)>4000:return None
    if t.startswith("count"):return result("r34_cartesian_count",f"{len(ar)} times {len(br)}",len(ar)*len(br),choices)
    return bind(choices,frozenset((*a,*b) for a in ar for b in br),len(ac)+len(bc),"r34_cartesian_product",f"ordered columns {(*ac,*bc)}")
