# SPDX-License-Identifier: Apache-2.0
"""Conditional simple effect."""
from mmlu_r37n_factorial_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    f,n,c,t=r
    m=re.fullmatch(r"what is the simple effect of ([a-z][a-z0-9_]*) at ([a-z][a-z0-9_]*)=([+-])",t)
    if not m:return None
    if m[1]==m[2] or not {m[1],m[2]}<=set(f):return None
    i,j=f.index(m[1]),f.index(m[2])
    rows={k:v for k,v in c.items() if k[j]==m[3]}
    v=sum(v*(1 if k[i]=="+" else -1) for k,v in rows.items())/F(len(rows),2)
    return result("r37_factorial_simple_effect","Conditional simple effect",v,choices)
