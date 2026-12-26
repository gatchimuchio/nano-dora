# SPDX-License-Identifier: Apache-2.0
"""Union-compatible relation operations respecting field order and type."""
from mmlu_r33n_relational_records import N,split,bind,bounded
from mmlu_model_support import result
import re
def operation(a,b,op):
    ac,ar=a;bc,br=b
    if ac!=bc or (ar and br and any(type(x)!=type(y) for x,y in zip(ar[0],br[0]))):raise ValueError("incompatible schemas")
    x,y=set(ar),set(br)
    v={"union":x|y,"intersect":x&y,"except":x-y,"symmetric difference":x^y}[op]
    return len(ac),frozenset(v)
@bounded
def infer(q,choices):
    s=split(q)
    if not s:return None
    ts,t=s
    m=re.fullmatch(rf"(?:select \* from )?({N}) (union|intersect|except|symmetric difference) (?:select \* from )?({N})",t)
    if m and m[1] in ts and m[3] in ts:
        w,v=operation(ts[m[1]],ts[m[3]],m[2])
        return bind(choices,v,w,"r34_relational_set_operation",f"{m[1]} {m[2]} {m[3]} with identical schemas")
    m=re.fullmatch(rf"(?:count|what is the cardinality of) ({N}) (union|intersect|except|symmetric difference) ({N})",t)
    if m and m[1] in ts and m[3] in ts:
        _,v=operation(ts[m[1]],ts[m[3]],m[2]);return result("r34_relational_set_count",f"exact {m[2]} rows",len(v),choices)
    return None
