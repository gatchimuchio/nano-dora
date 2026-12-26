# SPDX-License-Identifier: Apache-2.0
"""Evaluate dimensions of explicitly supplied formula products and quotients."""
import re
from mmlu_r33n_dimensions import parse,combine,BASE
from fractions import Fraction as F
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:what is|which(?: of the following)? is) (?:the )?dimensionally consistent (?:unit|expression) for the (product|quotient) of (.+?) and (.+)",raw,re.I)
    if not m:return None
    a,b=parse(m[2]),parse(m[3]);rows=[parse(c) for c in choices]
    if not a or not b or None in rows:return None
    v=combine(a,b,1 if m[1].lower()=="product" else -1)
    hits=[i for i,x in enumerate(rows) if x[0]==v[0]]
    if len(hits)==1:return hits[0],"r33_dimension_product",f"derived vector {v[0]} from {a[0]}, {b[0]}",repr(v[0])
    return None
