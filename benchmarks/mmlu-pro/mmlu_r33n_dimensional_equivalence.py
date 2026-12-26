# SPDX-License-Identifier: Apache-2.0
"""Compare dimensional homogeneity independently of numeric conversion factors."""
import re
from mmlu_r33n_dimensions import parse
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"which(?: of the following)?(?: (?:unit|expression|combination))? (?:has|is) (?:the )?(same dimensions as|dimensionally equivalent to|exactly equivalent to the unit|\bsame unit as)[: ]+(.+)",raw,re.I)
    if not m:return None
    a=parse(m[2]);rows=[parse(c) for c in choices]
    if a is None or None in rows:return None
    exact=m[1].lower() in ("exactly equivalent to the unit","same unit as")
    hits=[i for i,v in enumerate(rows) if (v==a if exact else v[0]==a[0])]
    if len(hits)==1:return hits[0],"r33_dimensional_equivalence",f"unit vectors {rows}; exact scale={exact}",repr(a)
    return None
