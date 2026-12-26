# SPDX-License-Identifier: Apache-2.0
"""Selection and distinct projection of finite relations."""
import re
from mmlu_model_support import result
from mmlu_r33n_relational_records import N,split,select,project,bind
from mmlu_r33n_relational_records import bounded
@bounded
def infer(q,choices):
    data=split(q)
    if not data:return None
    tables,t=data
    m=re.fullmatch(rf"select (distinct )?(\*|{N}(?:\s*,\s*{N})*) from ({N})(?: where (.+))?",t)
    if m and m[3] in tables:
        cols,rs=tables[m[3]];selected=select(rs,cols,m[4])
        targets=cols if m[2]=="*" else tuple(x.strip() for x in m[2].split(","))
        out=project(selected,cols,targets)
        if not m[1] and len(out)!=len(selected):return None
        return bind(choices,out,len(targets),"r33_relation_selection_projection",f"{len(rs)} input rows; {len(selected)} selection rows; columns {targets}")
    m=re.fullmatch(rf"how many (?:rows|tuples) (?:satisfy|meet) (.+?) in ({N})",t)
    if m and m[2] in tables:
        cols,rs=tables[m[2]];out=select(rs,cols,m[1])
        return result("r33_relational_selection_count",f"{len(out)} rows satisfy explicit predicates",len(out),choices)
    return None
