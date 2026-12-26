# SPDX-License-Identifier: Apache-2.0
"""Compound SI-unit scale conversion, preserving dimension and symbol case."""
import re
from mmlu_r31n_projection import _NUM,_quantity
from mmlu_r33n_dimensions import parse
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(rf"(?:convert|express|write) ({_NUM})\s+(.+?) (?:to|in|as) (.+)",raw,re.I)
    if not m:return None
    a,b=parse(m[2]),parse(m[3])
    if not a or not b or a[0]!=b[0]:return None
    try:answer=_quantity(m[1])*a[1]/b[1]
    except (ValueError,ArithmeticError):return None
    hits=[]
    for i,c in enumerate(choices):
        cm=re.fullmatch(rf"({_NUM})(?:\s*(.+))?",c.strip())
        if not cm or cm[2] and parse(cm[2])!=b:continue
        try:
            if _quantity(cm[1])==answer:hits.append(i)
        except (ValueError,ArithmeticError):continue
    if len(hits)==1:return hits[0],"r33_compound_dimension_conversion",f"dimension {a[0]}; scales {a[1]}/{b[1]}",str(answer)
    return None
