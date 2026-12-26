# SPDX-License-Identifier: Apache-2.0
"""Count joint premise models and argument countermodels."""
import re
from mmlu_model_support import clean,result
from mmlu_r31n_logic_ast import parse,formulas,worlds,truth
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:premises|formulas|constraints)\s*:\s*(.+)[.]\s*how many (?:truth assignments|valuations|models) satisfy (?:all of )?(?:the |these )?(?:premises|formulas|constraints)",q)
    if m:
        ps=formulas(m[1])
        if not ps:return None
        try:ws=worlds(ps)
        except ValueError:return None
        n=sum(all(truth(p,w) for p in ps) for w in ws)
        return result("r32_joint_model_count",f"{len(ws)} valuations checked against all premises",n,choices)
    m=re.fullmatch(r"premises\s*:\s*(.+)[.]\s*conclusion\s*:\s*(.+)[.]\s*how many (?:countermodels|counterexamples|valuations refute the argument)",q)
    if not m:return None
    ps=formulas(m[1]);t=parse(m[2])
    if not ps or t is None:return None
    try:ws=worlds((*ps,t))
    except ValueError:return None
    n=sum(all(truth(p,w) for p in ps) and not truth(t,w) for w in ws)
    return result("r32_countermodel_count",f"{len(ws)} valuations; premise true conclusion false",n,choices)
