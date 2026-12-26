# SPDX-License-Identifier: Apache-2.0
"""Expected payoff for explicit state probabilities."""
import re
from mmlu_r34n_decision_tables import parse,bind_action
from mmlu_r34n_dag import N
from mmlu_r34n_constraints import guarded
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=parse(q)
    if not r:return None
    states,rows,ps,t=r
    if ps is None:return None
    vs={n:sum(a*b for a,b in zip(row,ps)) for n,row in rows.items()}
    if t=="which action maximizes expected payoff":
        return bind_action(choices,rows,vs,"max","r34_expected_payoff_choice","exact expectation over state probabilities")
    m=re.fullmatch(rf"(?:what is|find) (?:the )?expected payoff of ({N})",t)
    if m and m[1] in vs:return result("r34_expected_payoff_value",f"probabilities {ps}; payoff row {rows[m[1]]}",vs[m[1]],choices)
    return None
