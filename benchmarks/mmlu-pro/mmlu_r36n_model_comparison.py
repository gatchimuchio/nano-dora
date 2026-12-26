# SPDX-License-Identifier: Apache-2.0
"""Compare independently specified model scenarios with exactly the same law and units."""
import re
from fractions import Fraction as F
from mmlu_r31n_projection import project
from mmlu_r36n_model_compiler import ALL
from mmlu_model_support import result,clean
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Compare exact scenarios: A: (.+?)\. B: (.+?)\. (Which scenario has the larger output|Find output B minus output A)",q,re.I)
    if not m:return None
    ps=[]
    for raw in m.groups()[:2]:
        rs=[r for mod in ALL if (r:=project(raw,mod)) is not None]
        if len(rs)!=1:return None
        ps.append(rs[0])
    a,b=ps
    if a.model is not b.model or a.output is not b.output:return None
    o=a.output
    if o.kind not in ("number","rate") or o.units or o.approximate:return None
    v,w=(o.solve(**dict(x.fields)) for x in ps)
    if any(type(n) not in (F,int) for n in (v,w)):return None
    trace=f"same exact model output law; A={v}, B={w}"
    if m[3].lower().startswith("find"):return result("r36_model_delta",trace,w-v,choices,o.kind)
    if v==w:return None
    label="a" if v>w else "b";hits=[i for i,c in enumerate(choices) if clean(c) in (label,f"scenario {label}")]
    if len(hits)==1:return hits[0],"r36_model_comparison",trace,label
    return None
