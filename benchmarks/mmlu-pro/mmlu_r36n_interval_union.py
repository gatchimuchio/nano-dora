# SPDX-License-Identifier: Apache-2.0
"""Merged coverage, uncovered gaps and connected components of interval union."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_interval_support import read,union
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    d,t=r;v=union(d.values());length=sum(b-a for a,b in v)
    values={"what is the total covered duration":length,
            "what is the total uncovered duration between the earliest start and latest end":v[-1][1]-v[0][0]-length,
            "how many connected coverage components are there":len(v)}
    if t in values:return result("r36_interval_union","sort intervals, merge touching or overlapping spans, compute stated measure",values[t],choices)
