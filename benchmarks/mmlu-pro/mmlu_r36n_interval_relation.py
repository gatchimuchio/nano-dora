# SPDX-License-Identifier: Apache-2.0
"""Exact qualitative Allen relation from two explicit intervals."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import read,relation,NAME
from mmlu_r35n_logic_support import bind_text
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    d,t=r
    m=re.fullmatch(rf"what is the allen relation of ({NAME}) to ({NAME})",t)
    if not m or not set(m.groups())<=set(d):return None
    v=relation(d[m[1]],d[m[2]])
    return bind_text(choices,{v},"r36_interval_allen_relation","compare the strictly ordered two start/end endpoint pairs")
