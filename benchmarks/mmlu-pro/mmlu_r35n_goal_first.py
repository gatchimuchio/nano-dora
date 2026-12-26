# SPDX-License-Identifier: Apache-2.0
"""Exact leading-goal projection for R35's independently declared models."""
import re
from mmlu_r35n_model_compiler import MODELS
from mmlu_r31n_projection import infer_models
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:find|calculate|determine|compute|what is) (?:the )?(.+?) (?:given that|given the following data:|for the following scenario:)\s*(.+)",raw,re.I)
    if not m:return None
    p=infer_models(m[2].strip(" .;")+". Find "+m[1],choices,MODELS)
    if p:return p[0],"r35_goal_first_"+p[1],p[2],p[3]
    return None
