# SPDX-License-Identifier: Apache-2.0
"""Model validity, satisfiability and modal extension cardinality."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import formula
from mmlu_r35n_kripke import read,evaluator,OPS
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,vs,t=r;run=evaluator(ns,es,vs)
    m=re.fullmatch(r"which formula is (valid in all worlds|satisfiable|false in all worlds)",t)
    if m:
        sets=[{w for w in ns if run(formula(clean(c),vs,OPS),w)} for c in choices]
        mode=m[1];hits=[i for i,s in enumerate(sets) if (s==ns if mode=="valid in all worlds" else bool(s) if mode=="satisfiable" else not s)]
        if len(hits)==1:return hits[0],"r35_kripke_model_validity",f"world supports {sets}",clean(choices[hits[0]])
    m=re.fullmatch(r"how many worlds satisfy (.+)",t)
    if m:
        f=formula(m[1],vs,OPS);ws={w for w in ns if run(f,w)}
        return result("r35_kripke_model_count",f"satisfying worlds {sorted(ws)}",len(ws),choices)
    return None
