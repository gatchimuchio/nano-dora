# SPDX-License-Identifier: Apache-2.0
"""Ordering and interval restrictions from point dates with explicit chronology."""
import re
from mmlu_model_support import clean
from mmlu_r32n_kb import kb,term
def infer(q,choices):
    q=clean(q);g=kb()
    m=re.fullmatch(r"which(?: of the following)?(?: (?:event|work|publication|document|treaty|institution|invention))? (?:occurred|was (?:founded|published|written|issued|signed|created|introduced)|took place) (before|after) (?:both )?(.+?) and (.+)",q)
    if m:
        a,b=g.date(m[2]),g.date(m[3]);ds=[g.date(c) for c in choices]
        if a is None or b is None or None in ds:return None
        hits=[i for i,v in enumerate(ds) if (v<min(a,b) if m[1]=="before" else v>max(a,b))]
        if len(hits)==1:return hits[0],"r32_two_date_restriction",f"explicit dates {a}, {b}; options {ds}",str(ds[hits[0]])
    m=re.fullmatch(r"which(?: of the following)?(?: (?:event|work|publication|document|treaty|institution|invention))? (?:occurred|was (?:founded|published|written|issued|signed|created|introduced)|took place) (?:strictly )?between (.+?) and (.+)",q)
    if m:
        a,b=g.date(m[1]),g.date(m[2]);ds=[g.date(c) for c in choices]
        if a is None or b is None or None in ds:return None
        hits=[i for i,v in enumerate(ds) if min(a,b)<v<max(a,b)]
        if len(hits)==1:return hits[0],"r32_temporal_between",f"strict bounds {a}, {b}; dates {ds}",str(ds[hits[0]])
    return None
