# SPDX-License-Identifier: Apache-2.0
"""Scoped named-subject claims with explicit true/false/unknown observations."""
import re
from mmlu_model_support import clean
from mmlu_r31n_claim_support import evaluate
from mmlu_r36n_kb import kb
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"which(?: of the following)?(?: (?:statement|claim|assertion|description))? (?:is|are) (?:the )?(?:most |factually )?(true|false|correct|incorrect|accurate)(?: (?:about|regarding|concerning) (.+))?",q)
    if not m:return None
    g=kb();topic=g.known(m[2]) if m[2] else None
    if m[2] and topic is None:return None
    want=m[1] in ("true","correct","accurate")
    rs=[evaluate(c,topic,g) for c in choices]
    if None in rs:return None # never turn absent knowledge into a refutation
    hits=[i for i,r in enumerate(rs) if r[0]==want]
    if len(hits)==1:return hits[0],"r36_complete_scoped_claim",repr(rs),str(want).lower()
    return None
