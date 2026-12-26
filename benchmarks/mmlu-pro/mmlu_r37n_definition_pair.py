# SPDX-License-Identifier: Apache-2.0
"""Ordered concept-description pairing with full independent feature witnesses."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r37n_kb import kb
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(r"which (?:ordered pair of descriptions|pair of definitions) correctly describes (.+?) and (.+?), respectively",clean(q))
    if not m:return None
    g=kb();a,b=map(g.known,m.groups())
    if not a or not b or a==b:return None
    hits=[]
    for i,c in enumerate(choices):
        parts=tuple(x.strip() for x in clean(c).strip("()").split(" || "))
        if len(parts)!=2:continue
        w,z=g.describe(parts[0],a),g.describe(parts[1],b)
        if w and z and not g.describe(parts[0],b) and not g.describe(parts[1],a):hits.append((i,w,z))
    if len(hits)==1:
        i,w,z=hits[0];return i,"r37_definition_pair",f"ordered full feature witnesses {a}: {w}; {b}: {z}",clean(choices[i])
