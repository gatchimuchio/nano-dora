# SPDX-License-Identifier: Apache-2.0
"""Contrast two known concepts with explicit, separately witnessed descriptions."""
import re
from mmlu_model_support import clean
from mmlu_r34n_constraints import guarded
from mmlu_r37n_kb import kb,term
@guarded
def infer(q,choices):
    m=re.fullmatch(r"which (?:statement|description|comparison) correctly distinguishes (.+?) from (.+)",clean(q))
    if not m:return None
    g=kb();a,b=map(g.known,m.groups())
    if not a or not b or a==b:return None
    hits=[]
    for i,c in enumerate(choices):
        rows=re.fullmatch(r"(.+?): (.+?)\s*;\s*(.+?): (.+)",clean(c))
        if not rows:continue
        x,y=g.known(rows[1]),g.known(rows[3])
        if x!=a or y!=b:continue
        wa,wb=g.describe(rows[2],a),g.describe(rows[4],b)
        if wa and wb and not g.describe(rows[2],b) and not g.describe(rows[4],a):hits.append((i,wa,wb))
    if len(hits)==1:return hits[0][0],"r37_semantic_distinction",repr(hits[0][1:]),term(choices[hits[0][0]])
