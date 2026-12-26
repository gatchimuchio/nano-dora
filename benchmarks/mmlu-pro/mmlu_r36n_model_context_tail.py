# SPDX-License-Identifier: Apache-2.0
"""Read complete observations preceding an explicit model scope and goal."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_model_prose_support import raw,route
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(?:given|with) (.+?), (?:for|in) (.+?), (?:what (?:is|are)|calculate|find|determine) (?:the )?(.+)",raw(q),re.I)
    if not m:return None
    return route(m[2]+": "+m[1]+". Find "+m[3],choices,"r36_model_context_tail")
