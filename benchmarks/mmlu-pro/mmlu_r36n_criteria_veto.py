# SPDX-License-Identifier: Apache-2.0
"""Outranking with explicit concordance threshold and per-criterion normalized veto."""
import re
from fractions import Fraction as F
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,normalized,weights,NUM,NAME
from mmlu_r35n_logic_support import bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(rf"criterion weights=\(([^()]+)\); concordance threshold=({NUM}); normalized veto gaps=\(([^()]+)\); does ({NAME}) outrank ({NAME})",t)
    if not m or m[4]==m[5] or not {m[4],m[5]}<=set(ds):return None
    w=weights(m[1],len(cs));lim=F(m[2]);raw=tuple(x.strip() for x in m[3].split(","))
    if len(raw)!=len(cs) or not 0<=lim<=1 or not all(re.fullmatch(NUM,x) for x in raw):return None
    veto=tuple(map(F,raw))
    if any(not 0<=v<=1 for v in veto):return None
    z=normalized(dirs,ds);a,b=z[m[4]],z[m[5]]
    con=sum(k for k,x,y in zip(w,a,b) if x>=y);ok=con>=lim and all(y-x<=gap for x,y,gap in zip(a,b,veto))
    return bind_bool(choices,ok,"r36_criteria_outrank","meet weighted concordance threshold with no normalized criterion gap exceeding its declared veto")
