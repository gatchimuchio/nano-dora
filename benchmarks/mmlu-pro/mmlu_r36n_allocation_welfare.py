# SPDX-License-Identifier: Apache-2.0
"""Utilitarian, egalitarian and Nash product welfare of a declared allocation."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_allocation_support import read,value
from mmlu_model_support import result
from math import prod
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    gs,v,al,t=r;u=[value(v,a,al[a]) for a in v]
    ops={"what is the utilitarian welfare":("sum",sum),"what is the egalitarian welfare":("min",min),"what is the nash welfare product":("product",prod)}
    if t not in ops:return None
    k,f=ops[t];return result("r36_allocation_welfare_"+k,"compute declared aggregate of own additive bundle utilities",f(u),choices)
