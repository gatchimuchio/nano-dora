# SPDX-License-Identifier: Apache-2.0
"""Enumerate a free variable's satisfying assignments in a closed finite structure."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_first_order import read,formula,evaluate
from mmlu_r35n_logic_support import NAME,names
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    dom,ps,t=r
    m=re.fullmatch(rf"(how many values of|which values of) ({NAME}) satisfy (.+)",t)
    if not m:return None
    f=formula(m[3],dom,ps,(m[2],));vs={v for v in dom if evaluate(f,dom,ps,{m[2]:v})}
    tr=f"evaluate formula for each possible value of {m[2]}; satisfying assignments {sorted(vs)}"
    if m[1].startswith("how"):return result("r35_first_order_witness_count",tr,len(vs),choices)
    hits=[]
    for i,c in enumerate(choices):
        try:s=names(clean(c))
        except ValueError:continue
        if s==vs:hits.append(i)
    if len(hits)==1:return hits[0],"r35_first_order_witness_set",tr,repr(sorted(vs))
