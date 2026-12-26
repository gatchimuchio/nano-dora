# SPDX-License-Identifier: Apache-2.0
"""Compare three or more complete named observations under exactly one output law."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_model_prose_support import raw,one,scalar
from mmlu_r35n_logic_support import bind_text
@guarded
def infer(q,choices):
    s=raw(q)
    m=re.fullmatch(r"Exact scenarios with a common model: (.+)\. Which scenario has the (largest|smallest) output",s,re.I)
    if not m:return None
    parts=re.split(r"\. Scenario ",m[1],flags=re.I);rows={};base=None
    for i,row in enumerate(parts):
        h=re.fullmatch(r"(?:Scenario )?([a-z][a-z0-9_]{0,15}): (.+)",row,re.I)
        if not h or h[1].lower() in rows:return None
        r=one(h[2])
        if base is None:base=r
        if r.model is not base.model or r.output is not base.output:return None
        rows[h[1].lower()]=scalar(r)
    if not 3<=len(rows)<=8:return None
    v=(max if m[2].lower()=="largest" else min)(rows.values());rs={k for k,n in rows.items() if n==v}
    if len(rs)!=1:return None
    return bind_text(choices,rs|{"scenario "+k for k in rs},"r37_model_scenario_rank",repr(sorted(rows.items())))
