# SPDX-License-Identifier: Apache-2.0
"""Left, right and full equijoins with explicit missing-row markers."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r33n_relational_records import split,N,scalar
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=split(q)
    if not r:return None
    ts,t=r
    m=re.fullmatch(rf"(?:what rows result from|how many rows result from) (left|right|full) outer join ({N}) and ({N}) on ({N})=({N})",t)
    if not m or m[2]==m[3] or not {m[2],m[3]}<=set(ts):return None
    lc,left=ts[m[2]];rc,right=ts[m[3]]
    if m[4] not in lc or m[5] not in rc or any("null" in row for row in (*left,*right)):return None
    i,j=lc.index(m[4]),rc.index(m[5])
    if left and right and type(left[0][i])!=type(right[0][j]):return None
    out={a+b for a in left for b in right if a[i]==b[j]}
    if m[1] in ("left","full"):out|={a+("null",)*len(rc) for a in left if not any(a[i]==b[j] for b in right)}
    if m[1] in ("right","full"):out|={("null",)*len(lc)+b for b in right if not any(a[i]==b[j] for a in left)}
    tr="explicit equijoin then pad unmatched rows with nulls on declared side; retain both schemas"
    if t.startswith("how"):return result("r35_outer_join_count",tr,len(out),choices)
    hits=[]
    for k,c in enumerate(choices):
        s=clean(c)
        if s=="{}":got=[]
        elif re.fullmatch(r"\{\s*\([^()]*\)(?:\s*,\s*\([^()]*\))*\s*\}",s):
            got=[tuple(scalar(v) for v in raw.split(",")) for raw in re.findall(r"\(([^()]*)\)",s)]
        else:continue
        if len(got)==len(out) and set(got)==out:hits.append(k)
    if len(hits)==1:return hits[0],"r35_outer_join_rows",tr,repr(sorted(out,key=repr))
