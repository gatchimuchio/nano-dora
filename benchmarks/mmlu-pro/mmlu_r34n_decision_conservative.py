# SPDX-License-Identifier: Apache-2.0
"""Wald maximin, maximax and Hurwicz ambiguity criteria."""
import re
from mmlu_r34n_decision_tables import parse,bind_action
from mmlu_r34n_constraints import guarded
from mmlu_model_support import number,NUM
@guarded
def infer(q,choices):
    r=parse(q)
    if not r:return None
    states,rows,ps,t=r
    if t in ("which action is selected by maximin","which action maximizes worst case payoff"):
        vs={n:min(v) for n,v in rows.items()};law="r34_wald_maximin"
    elif t in ("which action is selected by maximax","which action maximizes best case payoff"):
        vs={n:max(v) for n,v in rows.items()};law="r34_maximax"
    else:
        m=re.fullmatch(rf"which action maximizes the hurwicz criterion with optimism coefficient ({NUM})",t)
        if not m:return None
        a=number(m[1])
        if not 0<=a<=1:return None
        vs={n:a*max(v)+(1-a)*min(v) for n,v in rows.items()};law="r34_hurwicz"
    return bind_action(choices,rows,vs,"max",law,"criterion over complete payoff rows")
