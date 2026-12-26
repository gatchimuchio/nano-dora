# SPDX-License-Identifier: Apache-2.0
"""Instance-level uniqueness and referential integrity, not schema assumptions."""
from mmlu_r33n_relational_records import N,split,bounded
from mmlu_model_support import clean,result
import re
def keys(s,cols):
    ns=tuple(x.strip() for x in s.split(","))
    if len(ns)!=len(set(ns)) or not set(ns)<=set(cols):raise ValueError("unknown/duplicate column")
    return tuple(cols.index(x) for x in ns)
@bounded
def infer(q,choices):
    r=split(q)
    if not r:return None
    ts,t=r;m=re.fullmatch(rf"which column set uniquely identifies every row of ({N})",t)
    if m and m[1] in ts:
        cols,rs=ts[m[1]];hits=[]
        for i,c in enumerate(choices):
            x=re.fullmatch(r"\{([^{}]+)\}",clean(c))
            if not x:return None
            ix=keys(x[1],cols)
            if len({tuple(r[j] for j in ix) for r in rs})==len(rs):hits.append(i)
        if len(hits)==1:return hits[0],"r34_instance_unique_key",f"unique projection of all {len(rs)} rows",clean(choices[hits[0]])
    m=re.fullmatch(rf"how many rows of ({N}) violate the foreign key \(([^()]+)\) referencing ({N})\(([^()]+)\)",t)
    if m and m[1] in ts and m[3] in ts:
        ac,ar=ts[m[1]];bc,br=ts[m[3]];ai=keys(m[2],ac);bi=keys(m[4],bc)
        if len(ai)!=len(bi) or (ar and br and any(type(ar[0][i])!=type(br[0][j]) for i,j in zip(ai,bi))):return None
        bs={tuple(b[j] for j in bi) for b in br}
        if len(bs)!=len(br):return None
        v=sum(tuple(a[i] for i in ai) not in bs for a in ar)
        return result("r34_referential_integrity",f"{len(ar)} source tuples; {len(bs)} unique referenced keys",v,choices)
    return None
