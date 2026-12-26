# SPDX-License-Identifier: Apache-2.0
"""Map a single explicit role across ordered subjects without swapping identities."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,R,ROLES,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"which (?:ordered list|sequence) correctly gives (?:the )?({R}) of (.+), respectively",q)
    if not m:return None
    g=kb();r=ROLES[m[1]];ns=tuple(g.known(x) for x in m[2].split(";"))
    if not 2<=len(ns)<=8 or not all(ns) or len(set(ns))!=len(ns):return None
    vs=[g.step(n,r) for n in ns]
    if not all(vs):return None
    hits=[]
    for i,c in enumerate(choices):
        ps=tuple(x.strip() for x in clean(c).strip("()").split(";"))
        if len(ps)==len(ns) and all(any(g.role_equal(r,x,v) for v in vals) for x,vals in zip(ps,vs)):hits.append(i)
    if len(hits)==1:return hits[0],"r36_role_ordered_subjects",f"preserve ordered subject-role association: {tuple(zip(ns,vs))}",term(choices[hits[0]])
