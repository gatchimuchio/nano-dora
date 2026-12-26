# SPDX-License-Identifier: Apache-2.0
"""Smallest-cardinality unsatisfiable premise sets (not merely inclusion minimal)."""
from mmlu_r34n_constraints import guarded
from mmlu_r36n_belief_support import read,extensions,sets_answer,result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    ps,t=r
    if t not in ("what is the minimum cardinality of an inconsistent subset","which is a minimum-cardinality inconsistent subset"):return None
    ns,ws,ms,full=extensions(ps);sat=set(ms)
    # Downward closure of attainable satisfied masks; each subset is jointly satisfiable.
    for i in range(len(ns)):
        sat|={x&~(1<<i) for x in sat}
    bad=set(range(full+1))-sat
    if not bad:return None
    n=min(x.bit_count() for x in bad);ss={x for x in bad if x.bit_count()==n}
    tr="compute downward closure of all satisfiable premise sets; find smallest omitted set"
    if t.startswith("what"):return result("r36_min_unsat_count",tr,n,choices)
    return sets_answer(choices,ss,ns,"r36_min_unsat_core",tr)
