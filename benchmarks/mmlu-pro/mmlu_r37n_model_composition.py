# SPDX-License-Identifier: Apache-2.0
"""Evaluate independent observations using one identical exact output law."""
from fractions import Fraction as F
from mmlu_r31n_projection import project
from mmlu_r37n_model_compiler import ALL
def evaluate(scenarios):
    if not 1<=len(scenarios)<=30:raise ValueError("scenario bound")
    records=[]
    for raw in scenarios:
        rs=[r for mod in ALL if (r:=project(raw,mod)) is not None]
        if len(rs)!=1:raise ValueError("nonunique observation")
        records.append(rs[0])
    first=records[0];out=first.output
    if any(x.model is not first.model or x.output is not out for x in records):raise ValueError("different model or goal")
    if out.approximate or out.kind not in ("number","rate"):raise ValueError("not exact scalar")
    vals=tuple(out.solve(**dict(x.fields)) for x in records)
    if any(type(v) not in (int,F) for v in vals):raise ValueError("not exact number")
    return out,tuple(F(v) for v in vals)
