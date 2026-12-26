# SPDX-License-Identifier: Apache-2.0
"""Move an explicit leading calculation goal into the standard model record."""
import re
from mmlu_r31n_projection import infer_models
from mmlu_r31n_quant_compiler import MODELS as PREV
from mmlu_r32n_model_compiler import MODELS
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:find|calculate|determine|compute|what is) (?:the )?(.+?) (?:given that|given the following data:|for the following scenario:)\s*(.+)",raw,re.I)
    if not m:return None
    p=infer_models(m[2].strip(" .;")+". Find "+m[1],choices,(*PREV,*MODELS))
    if p:return p[0],"r32_goal_first_"+p[1],p[2],p[3]
    return None
