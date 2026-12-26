# SPDX-License-Identifier: Apache-2.0
"""Multiple independently named output laws, all bound to one complete observation record."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,one,scalar
from mmlu_model_support import match_numeric,clean
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(.+?)\. Find the ordered outputs: (.+)",raw(q),re.I)
    if not m:return None
    ts=tuple(x.strip() for x in m[2].split(";"))
    if not 2<=len(ts)<=6 or len(set(ts))!=len(ts):return None
    rs=[one(m[1]+". Find "+t) for t in ts];r=rs[0]
    if any(x.model is not r.model or x.fields!=r.fields for x in rs):return None
    if len({id(x.output) for x in rs})!=len(rs):return None
    vs=[scalar(x) for x in rs];hits=[]
    for i,c in enumerate(choices):
        xs=tuple(x.strip() for x in clean(c).strip("()").split(";"))
        if len(xs)==len(vs) and all(match_numeric(v,(x,),o.kind,units=o.units)==0 for v,x,o in zip(vs,xs,(r.output for r in rs))):hits.append(i)
    if len(hits)==1:return hits[0],"r37_model_multi_output",f"one full record {r.fields}; ordered laws {[(x.output.law,str(v)) for x,v in zip(rs,vs)]}",repr(vs)
