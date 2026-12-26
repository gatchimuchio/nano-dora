# SPDX-License-Identifier: Apache-2.0
"""Natural equijoin with explicit attributes and checked types."""
import re
from mmlu_model_support import result
from mmlu_r33n_relational_records import N,split,project,bind
def join(a,b):
    ac,ar=a;bc,br=b
    shared=tuple(x for x in ac if x in bc)
    if not shared:raise ValueError("no common join key")
    ai=tuple(ac.index(x) for x in shared);bi=tuple(bc.index(x) for x in shared)
    extra=tuple(x for x in bc if x not in ac);ei=tuple(bc.index(x) for x in extra)
    if ar and br and any(type(ar[0][i])!=type(br[0][j]) for i,j in zip(ai,bi)):raise ValueError("join types")
    out=tuple((*x,*(y[j] for j in ei)) for x in ar for y in br if tuple(x[i] for i in ai)==tuple(y[j] for j in bi))
    if len(out)>2048:raise ValueError("join budget")
    return (*ac,*extra),out
from mmlu_r33n_relational_records import bounded
@bounded
def infer(q,choices):
    data=split(q)
    if not data:return None
    tabs,t=data
    m=re.fullmatch(rf"select (distinct )?(\*|{N}(?:\s*,\s*{N})*) from ({N}) natural join ({N})",t)
    if m and m[3] in tabs and m[4] in tabs and m[3]!=m[4]:
        cols,rs=join(tabs[m[3]],tabs[m[4]])
        keys=cols if m[2]=="*" else tuple(x.strip() for x in m[2].split(","))
        out=project(rs,cols,keys)
        if not m[1] and len(out)!=len(rs):return None
        return bind(choices,out,len(keys),"r33_natural_join_projection",f"join keys respected; {len(rs)} rows; columns {keys}")
    m=re.fullmatch(rf"(?:how many rows are in|what is the cardinality of) (?:the )?natural join of ({N}) and ({N})",t)
    if m and m[1] in tabs and m[2] in tabs and m[1]!=m[2]:
        cols,rs=join(tabs[m[1]],tabs[m[2]])
        return result("r33_natural_join_count",f"natural join on {cols}; exact rows",len(rs),choices)
    return None
