# SPDX-License-Identifier: Apache-2.0
"""Relational division: every divisor tuple must match a dividend tuple."""
from mmlu_r33n_relational_records import N,split,bind,bounded
from mmlu_model_support import result
import re
@bounded
def infer(q,choices):
    s=split(q)
    if not s:return None
    ts,t=s;m=re.fullmatch(rf"(?:return|find|count) (?:the )?relational division of ({N}) by ({N})",t)
    if not m or m[1] not in ts or m[2] not in ts:return None
    ac,ar=ts[m[1]];bc,br=ts[m[2]]
    if not set(bc)<set(ac):return None
    ix=tuple(ac.index(k) for k in bc);ox=tuple(i for i,k in enumerate(ac) if k not in bc)
    if ar and br and any(type(ar[0][i])!=type(br[0][j]) for j,i in enumerate(ix)):return None
    d={}
    for row in ar:d.setdefault(tuple(row[j] for j in ox),set()).add(tuple(row[j] for j in ix))
    v=frozenset(k for k,s in d.items() if set(br)<=s)
    trace=f"forall divisor tuple among {len(br)}; quotient columns {tuple(ac[i] for i in ox)}"
    if t.startswith("count"):return result("r34_division_count",trace,len(v),choices)
    return bind(choices,v,len(ox),"r34_relational_division",trace)
