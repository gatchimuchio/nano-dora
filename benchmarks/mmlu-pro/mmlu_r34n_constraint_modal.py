# SPDX-License-Identifier: Apache-2.0
"""Universal, existential and impossibility claims over complete CSP worlds."""
from mmlu_r34n_constraints import source,guarded,test
from mmlu_model_support import clean
import re
@guarded
def infer(q,choices):
    s=source(q)
    if not s:return None
    ds,ws,t=s
    if not ws:return None
    m=re.fullmatch(r"which(?: of the following)?(?: (?:statement|constraint|condition))? (must be true|could be true|cannot be true|must be false)",t)
    if not m:return None
    fs=[test(clean(c),set(ds)) for c in choices]
    if None in fs:return None
    rows=[tuple(f(w) for w in ws) for f in fs];mode=m[1]
    hits=[i for i,v in enumerate(rows) if (all(v) if mode=="must be true" else any(v) if mode=="could be true" else not any(v))]
    if len(hits)==1:return hits[0],"r34_csp_modal",f"{len(ws)} complete models; {mode}; truth counts {tuple(sum(v) for v in rows)}",clean(choices[hits[0]])
    return None
