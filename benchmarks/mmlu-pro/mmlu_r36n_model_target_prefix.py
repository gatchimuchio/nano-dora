# SPDX-License-Identifier: Apache-2.0
"""Natural 'what would ... be' with explicit context and complete data."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_model_prose_support import raw,one
@guarded
def infer(q,choices):
    m=re.fullmatch(r"what would (?:the )?(.+?) be (?:in|for) (.+)",raw(q),re.I)
    if not m:return None
    rs=[]
    # Context may contain "with". Require a unique complete record before choices.
    for sep in re.finditer(r" (?:with|given|having) ",m[2],re.I):
        s=m[2][:sep.start()]+": "+m[2][sep.end():]+". Find "+m[1]
        try:r=one(s)
        except ValueError:continue
        rs.append(r)
    if len(rs)!=1:return None
    r=rs[0];p=r.output.bind(dict(r.fields),choices)
    if p:return p[0],"r36_model_target_prefix_"+p[1],f"complete typed record {r.fields}; {p[2]}",p[3]
