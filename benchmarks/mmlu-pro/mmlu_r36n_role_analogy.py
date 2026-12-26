# SPDX-License-Identifier: Apache-2.0
"""Analogy via explicit directed relations; ambiguous bridges abstain."""
import re
from mmlu_model_support import clean
from mmlu_r36n_kb import kb,term
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(.+?) is to (.+?) as (.+?) is to (?:what|which(?: of the following)?|___+)",q)
    if not m:m=re.fullmatch(r"complete the analogy:\s*(.+?)\s*:\s*(.+?)\s*::\s*(.+?)\s*:\s*(?:what|\?|___+)",q)
    if not m:return None
    g=kb();a,b,c=map(g.resolve,m.groups())
    if not a or not b or not c or a==b or a==c:return None
    witnesses=[]
    for (n,r),vs in g.facts.items():
        if n==a and any(g.role_equal(r,b,v) for v in vs):
            vals=g.step(c,r)
            if vals:witnesses.append((r,False,vals))
        elif n==b and any(g.role_equal(r,a,v) for v in vs):
            vals=g.step(c,r,True)
            if vals:witnesses.append((r,True,vals))
    if not witnesses:return None
    # Every usable relation bridge must produce the same unique candidate.
    rows=[]
    for r,rev,vals in witnesses:
        i=g.select_values(choices,vals,None if rev else r)
        if i is None:return None
        rows.append(i)
    if len(set(rows))==1:return rows[0],"r36_directed_role_analogy",repr(witnesses),term(choices[rows[0]])
    return None
