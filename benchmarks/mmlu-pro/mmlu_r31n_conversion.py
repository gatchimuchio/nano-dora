# SPDX-License-Identifier: Apache-2.0
"""Explicit unit-scale conversion, preserving case and requested dimension."""
import re
from mmlu_model_support import NUM,number
from mmlu_r31n_units import observed
from mmlu_r31n_number_words import value as words
def infer(q,choices):
    raw=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:convert|express|write) (.+?) (?:to|in|as) (.+)",raw,re.I)
    if not m:return None
    b=observed(m[2])
    if not b:return None
    vals=[]
    for part in re.finditer(" ",m[1]):
        left,right=m[1][:part.start()],m[1][part.end():]
        a=observed(right)
        if not a or a[0]!=b[0]:continue
        try:n=number(left) if re.fullmatch(NUM,left) else words(left)
        except (ValueError,ArithmeticError):continue
        vals.append((n,a))
    if len(vals)!=1:return None
    n,a=vals[0];x=n*a[1]/b[1];hits=[]
    for i,c in enumerate(choices):
        m2=re.fullmatch(rf"({NUM})(?:\s*(.+))?",c.strip())
        if not m2 or (m2[2] and observed(m2[2])!=b):continue
        try:
            if number(m2[1])==x:hits.append(i)
        except ValueError:continue
    if len(hits)==1:return hits[0],"r31_unit_conversion",f"{a[0]}: {n}*{a[1]}/{b[1]}",str(x)
    return None
