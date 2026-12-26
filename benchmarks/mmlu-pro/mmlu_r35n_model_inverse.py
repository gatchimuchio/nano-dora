# SPDX-License-Identifier: Apache-2.0
"""Invert an exact model over an independently specified finite input domain."""
import re
from fractions import Fraction as F
from mmlu_r31n_projection import project
from mmlu_r35n_model_compiler import ALL
from mmlu_model_support import result,number
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Inverse model: (.+?)\. Domain of @x=\{([^{}]+)\}\. Observed output=(.+?)\. Find @x",raw,re.I)
    if not m or m[1].count("@x")!=1:return None
    vs=tuple(number(v.strip()) for v in m[2].split(","))
    if not 1<=len(vs)<=30 or len(vs)!=len(set(vs)):return None
    observed=number(m[3]);hits=[];model=None
    for v in vs:
        scenario=m[1].replace("@x",str(v))
        matches=[p for mod in ALL if (p:=project(scenario,mod)) is not None]
        if len(matches)!=1:return None
        p=matches[0];out=p.output
        if out.kind not in ("rate","number") or out.units or out.approximate:return None
        if model is None:model=p.model
        elif model is not p.model:return None
        val=out.solve(**dict(p.fields))
        if type(val) not in (int,F):return None
        if val==observed:hits.append(v)
    if len(hits)!=1:return None
    return result("r35_model_inverse",f"exact evaluated input domain {vs}; observed output {observed}; unique preimage",hits[0],choices)
