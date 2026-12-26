# SPDX-License-Identifier: Apache-2.0
"""Tight attainable extrema or explicitly requested suprema/infima."""
import re
from mmlu_model_support import clean,result
from mmlu_r33n_difference_constraints import NAME,premises,closure
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"(?:real difference constraints|difference constraints|real-valued constraints|constraints)\s*:\s*(.+)[.;]\s*(?:what is|find|determine) (?:the )?(maximum|minimum|supremum|infimum)(?: possible value| value)? of ({NAME})\s*-\s*({NAME})",q)
    if not m:return None
    rows=premises(m[1])
    if not rows:return None
    ds=closure(rows)
    if ds is None:return None
    high=m[2] in ("maximum","supremum");v=ds.get((m[3],m[4]) if high else (m[4],m[3]))
    if v is None or (v[1] and m[2] in ("maximum","minimum")):return None
    return result("r33_difference_extremum",f"tight exact bound {v}; {m[2]}",v[0] if high else -v[0],choices)
