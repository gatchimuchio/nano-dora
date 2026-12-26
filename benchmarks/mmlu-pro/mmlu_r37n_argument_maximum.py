# SPDX-License-Identifier: Apache-2.0
"""Maximum cardinality admissible or conflict-free set."""
from mmlu_r37n_argument_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ns,es,t=r
    m=re.fullmatch(rf"what is the maximum cardinality of an? (admissible|conflict-free) (?:extension|set)",t)
    if not m:return None
    ex=extensions(ns,es)
    return result("r37_argument_maximum",f"exhaustive {m[1]} set sizes",max(map(len,ex[m[1]])),choices)
