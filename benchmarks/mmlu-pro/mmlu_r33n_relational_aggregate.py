# SPDX-License-Identifier: Apache-2.0
"""Exact aggregate values, including grouped numeric relations."""
import re
from collections import defaultdict
from fractions import Fraction as F
from mmlu_model_support import result
from mmlu_r33n_relational_records import N,split,select,bind
def aggregate(op,col,cols,rs):
    if col=="*" and op=="count":return F(len(rs))
    if col not in cols:raise ValueError("unknown aggregate column")
    if op=="count":return F(len(rs)) # declared finite records are non-null
    vs=tuple(r[cols.index(col)] for r in rs)
    if not vs or any(type(v)!=F for v in vs):raise ValueError("numeric nonempty aggregate")
    if op=="sum":return sum(vs)
    if op=="avg":return sum(vs)/len(vs)
    return (min if op=="min" else max)(vs)
from mmlu_r33n_relational_records import bounded
@bounded
def infer(q,choices):
    data=split(q)
    if not data:return None
    tabs,t=data
    m=re.fullmatch(rf"select (sum|avg|min|max|count)\(({N}|\*)\) from ({N})(?: where (.+))?",t)
    if m and m[3] in tabs:
        cols,rs=tabs[m[3]];rs=select(rs,cols,m[4])
        return result("r33_relational_aggregate",f"{len(rs)} selected rows; {m[1]}({m[2]})",aggregate(m[1],m[2],cols,rs),choices)
    m=re.fullmatch(rf"select ({N}),\s*(sum|avg|min|max|count)\(({N}|\*)\) from ({N}) group by ({N})",t)
    if not m or m[4] not in tabs or m[1]!=m[5]:return None
    cols,rs=tabs[m[4]]
    if m[1] not in cols:return None
    ix=cols.index(m[1]);groups=defaultdict(list)
    for r in rs:groups[r[ix]].append(r)
    out=frozenset((k,aggregate(m[2],m[3],cols,v)) for k,v in groups.items())
    return bind(choices,out,2,"r33_relational_grouped_aggregate",f"{len(groups)} groups; {m[2]}({m[3]})")
