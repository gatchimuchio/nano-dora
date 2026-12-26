# SPDX-License-Identifier: Apache-2.0
"""Weighted pairwise concordance on explicit directed criteria."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r36n_criteria_support import read,oriented,weights,NAME
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    cs,dirs,ds,t=r
    m=re.fullmatch(rf"criterion weights=\(([^()]+)\); what is the concordance of ({NAME}) over ({NAME})",t)
    if not m or m[2]==m[3] or not {m[2],m[3]}<=set(ds):return None
    w=weights(m[1],len(cs));z=oriented(dirs,ds);v=sum(k for k,x,y in zip(w,z[m[2]],z[m[3]]) if x>=y)
    return result("r36_criteria_concordance","sum criterion weights on which first alternative is at least as good as second",v,choices,"rate")
