# SPDX-License-Identifier: Apache-2.0
"""Minimum-cardinality component diagnoses of explicitly stated conflict sets."""
import re,itertools
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import names
from mmlu_r36n_belief_support import sets_answer
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"conflict diagnosis: components=(\{[^{}]+\}); conflict sets: (.+)\. (.+)",clean(q))
    if not m:return None
    ns=tuple(sorted(names(m[1])));ss=[names(s.strip()) for s in m[2].split(";")]
    if not 1<=len(ns)<=16 or not 1<=len(ss)<=24 or any(not s or not s<=set(ns) for s in ss):return None
    masks=[sum(1<<i for i,n in enumerate(ns) if n in s) for s in ss]
    for n in range(1,len(ns)+1):
        valid={sum(1<<i for i in inds) for inds in itertools.combinations(range(len(ns)),n)}
        valid={x for x in valid if all(x&s for s in masks)}
        if not valid:continue
        tr="smallest component subsets intersecting every explicitly established conflict"
        if m[3]=="what is the minimum diagnosis size":return result("r36_diagnosis_size",tr,n,choices)
        if m[3]=="how many minimum diagnoses exist":return result("r36_diagnosis_count",tr,len(valid),choices)
        if m[3]=="which is a minimum-cardinality diagnosis":return sets_answer(choices,valid,ns,"r36_diagnosis_set",tr)
        return None
