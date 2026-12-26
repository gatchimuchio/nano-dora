# SPDX-License-Identifier: Apache-2.0
"""Project satisfying models onto variable domain without uniqueness assumption."""
from mmlu_r34n_constraints import source,guarded
from mmlu_structural_counterfactual import NAME
from mmlu_model_support import clean,number,result
import re
@guarded
def infer(q,choices):
    s=source(q)
    if not s:return None
    ds,ws,t=s
    if not ws:return None
    m=re.fullmatch(rf"(?:find|what are) (?:the )?(?:possible values|feasible values) of ({NAME})",t)
    if m and m[1] in ds:
        vs={w[m[1]] for w in ws};hits=[]
        for i,c in enumerate(choices):
            x=re.fullmatch(r"\{([^{}]+)\}",clean(c))
            if x:
                try:out=tuple(number(a.strip()) for a in x[1].split(","))
                except ValueError:continue
                if len(set(out))==len(out) and set(out)==vs:hits.append(i)
        if len(hits)==1:return hits[0],"r34_csp_projection",f"exact projection of {len(ws)} assignments onto {m[1]}",repr(sorted(vs))
    m=re.fullmatch(rf"(?:how many distinct|count the distinct) (?:possible )?values (?:can|does) ({NAME}) (?:take|have)",t)
    if m and m[1] in ds:return result("r34_csp_projected_count",f"distinct values of {m[1]} across models",len({w[m[1]] for w in ws}),choices)
    return None
