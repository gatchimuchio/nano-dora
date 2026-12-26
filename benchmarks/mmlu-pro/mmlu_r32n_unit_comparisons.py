# SPDX-License-Identifier: Apache-2.0
"""Compare explicit same-dimension quantities after exact scale projection."""
import re
from mmlu_r31n_units import observed
from mmlu_model_support import clean
from mmlu_r31n_projection import _quantity,_NUM
def value(s):
    m=re.fullmatch(rf"({_NUM})\s*(.+)",s.strip())
    if not m:return None
    u=observed(m[2])
    if not u:return None
    try:return u[0],_quantity(m[1])*u[1]
    except ValueError:return None
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"which(?: of the following)?(?: (?:quantity|measurement|value|amount|length|mass|energy|power|pressure|force|distance|speed|duration))? (?:has|is|represents) (?:the )?(largest|greatest|highest|smallest|lowest|least)(?: value| magnitude)?",q)
    if not m:return None
    rows=[value(c) for c in choices]
    if None in rows or len({d for d,v in rows})!=1 or any(v<0 for d,v in rows):return None
    v=(max if m[1] in ("largest","greatest","highest") else min)(x for _,x in rows)
    hits=[i for i,(_,x) in enumerate(rows) if x==v]
    if len(hits)==1:return hits[0],"r32_dimensioned_comparison",repr(rows),str(v)
    return None
