# SPDX-License-Identifier: Apache-2.0
"""Expected value of perfect state information independent of answer options."""
from mmlu_r34n_decision_tables import parse
from mmlu_r34n_constraints import guarded
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=parse(q)
    if not r:return None
    states,rows,ps,t=r
    if ps is None or t not in ("find the expected value of perfect information","what is the expected value of perfect information"):return None
    informed=sum(p*m for p,m in zip(ps,map(max,zip(*rows.values()))))
    prior=max(sum(p*v for p,v in zip(ps,a)) for a in rows.values())
    return result("r34_perfect_information_value",f"perfect information {informed}; best prior action {prior}",informed-prior,choices)
