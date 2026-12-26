# SPDX-License-Identifier: Apache-2.0
"""Ratios or relative changes of exact scalar model outputs with identical units."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_model_composition import evaluate
from mmlu_model_support import result
@guarded
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"Compare exact scenarios: A: (.+?)\. B: (.+?)\. (Find the ratio of output B to output A|Find the relative change from output A to output B)",q,re.I)
    if not m:return None
    out,(a,b)=evaluate(m.groups()[:2])
    if not a:return None
    v=b/a if m[3].lower().startswith("find the ratio") else (b-a)/a
    return result("r35_model_ratio",f"identical output law and units; A={a}; B={b}; declared ratio or relative change",v,choices,"number" if m[3].lower().startswith("find the ratio") else "rate")
