# SPDX-License-Identifier: Apache-2.0
"""Grouped aggregate predicates with explicit comparison and numeric semantics."""
import re
from collections import defaultdict
from fractions import Fraction as F
from mmlu_r34n_constraints import guarded
from mmlu_r33n_relational_records import split,N,scalar
from mmlu_model_support import NUM,result
@guarded
def infer(q,choices):
    r=split(q)
    if not r:return None
    ts,t=r
    m=re.fullmatch(rf"how many groups in ({N}) grouped by ({N}) having (count\(\*\)|(?:sum|avg|min|max)\(({N})\))\s*(<=|>=|!=|=|<|>)\s*({NUM})",t)
    if not m or m[1] not in ts:return None
    cols,rs=ts[m[1]]
    if m[2] not in cols or m[4] and m[4] not in cols:return None
    g=defaultdict(list)
    for row in rs:g[row[cols.index(m[2])]].append(row[cols.index(m[4])] if m[4] else F(1))
    cut=scalar(m[6]);op=m[5];hits=0
    for vs in g.values():
        if any(type(v)!=F for v in vs):return None
        v=len(vs) if not m[4] else {"sum":sum,"avg":lambda x:sum(x)/len(x),"min":min,"max":max}[m[3].split("(")[0]](vs)
        hits+=int({"<":v<cut,">":v>cut,"<=":v<=cut,">=":v>=cut,"=":v==cut,"!=":v!=cut}[op])
    return result("r35_relational_having","form groups, evaluate declared aggregate after grouping, count satisfying groups",hits,choices)
