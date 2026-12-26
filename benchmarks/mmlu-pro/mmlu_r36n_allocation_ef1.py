# SPDX-License-Identifier: Apache-2.0
"""Envy-freeness up to removal of one good (EF1) and any good (EFX positive items)."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_allocation_support import read,value
from mmlu_r35n_logic_support import bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    gs,v,al,t=r
    if t not in ("is this allocation ef1","is this allocation efx for positively valued goods"):return None
    ok=True
    for a in v:
        own=value(v,a,al[a])
        for b in v:
            if a==b:continue
            other=value(v,a,al[b])
            if own>=other:continue
            removed=[own>=other-v[a][g] for g in al[b] if v[a][g]>0]
            ok=ok and (all(removed) if "efx" in t else any(removed))
    return bind_bool(choices,ok,"r36_allocation_efx" if "efx" in t else "r36_allocation_ef1","evaluate utility after removing each positively valued good from every envied bundle")
