# SPDX-License-Identifier: Apache-2.0
"""Existential and anti-existential joins preserve left relation identity."""
from mmlu_r33n_relational_records import N,split,bind,bounded
from mmlu_model_support import result
import re
@bounded
def infer(q,choices):
    s=split(q)
    if not s:return None
    ts,t=s;m=re.fullmatch(rf"(?:return|find|count) (?:the )?(left semijoin|left antijoin) of ({N}) and ({N})",t)
    if not m or m[2] not in ts or m[3] not in ts:return None
    ac,ar=ts[m[2]];bc,br=ts[m[3]];ks=tuple(k for k in ac if k in bc)
    if not ks:return None
    ai=tuple(ac.index(k) for k in ks);bi=tuple(bc.index(k) for k in ks)
    if ar and br and any(type(ar[0][i])!=type(br[0][j]) for i,j in zip(ai,bi)):return None
    rkeys={tuple(y[j] for j in bi) for y in br};expected=m[1]=="left semijoin"
    v=frozenset(x for x in ar if (tuple(x[i] for i in ai) in rkeys)==expected)
    if t.startswith("count"):return result("r34_semijoin_count",f"left role {m[2]}; common keys {ks}",len(v),choices)
    return bind(choices,v,len(ac),"r34_semijoin",f"{m[1]}, left role {m[2]}, common keys {ks}")
