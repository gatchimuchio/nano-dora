# SPDX-License-Identifier: Apache-2.0
"""Inverse multi-role joins with a shared, explicitly named intermediate node."""
import re
from mmlu_model_support import clean
from mmlu_r32n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
from mmlu_r32n_role_paths import BLOCK
def infer(q,choices):
    q=clean(q)
    if len(q)>900 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (?:the )?({R}) of (.+)",q)
    if not m:return None
    outer,inner=VERBS[m[1]],ROLES[m[2]];subject=g.known(m[3])
    if not subject:return None
    middle=g.step(subject,inner)
    if len(middle)!=1:return None
    nodes=g.step(middle[0],outer,True)
    i=g.select(choices,nodes)
    if i is not None:return i,"r32_inverted_role_join",f"{subject} --{inner}--> {middle[0]} <--{outer}-- {nodes}",term(choices[i])
    return None
