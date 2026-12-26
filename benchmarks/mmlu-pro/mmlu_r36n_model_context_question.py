# SPDX-License-Identifier: Apache-2.0
"""Read questions with the goal between named context and complete observations."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_model_prose_support import raw,route
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(?:in|for|consider) (.+?), (?:what (?:is|are|would be)|find|calculate|determine) (?:the )?(.+?) (?:if|when|given that) (.+)",raw(q),re.I)
    if not m:return None
    return route(m[1]+": "+m[3]+". Find "+m[2],choices,"r36_model_context_question")
