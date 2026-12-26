# SPDX-License-Identifier: Apache-2.0
"""Count matches of declared singleton role values across an explicit roster."""
import re
from mmlu_r37n_kb import kb,R,ROLES
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"roster: (.+)\. how many have (?:the )?({R}) (?:equal to|of) (.+)",q)
    if not m:return None
    g=kb();r=ROLES[m[2]]
    if r not in ("year","start_year","end_year","capital","seat"):return None
    ns=tuple(g.known(x) for x in m[1].split(";"))
    if not 2<=len(ns)<=30 or not all(ns) or len(set(ns))!=len(ns):return None
    vs=[g.step(n,r) for n in ns]
    if any(len(v)!=1 for v in vs) or not g.resolve(m[3]):return None
    v=sum(g.role_equal(r,vals[0],m[3]) for vals in vs)
    return result("r37_role_roster_count",f"explicit singleton {r} for every roster subject {tuple(zip(ns,vs))}",v,choices)
