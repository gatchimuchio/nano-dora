# SPDX-License-Identifier: Apache-2.0
"""Historical point/interval arithmetic, without assuming missing endpoints."""
import re
from mmlu_model_support import clean,result
from mmlu_r31n_kb import kb,term
from mmlu_r30n_temporal import distance
def interval(g,s):
    a,b=g.date(s,"start_year"),g.date(s,"end_year")
    return (a,b) if a is not None and b is not None and a<=b else None
def infer(q,choices):
    q=clean(q);g=kb()
    m=re.fullmatch(r"which(?: of the following)?(?: (?:event|period|movement|era|conflict|historical period))? (?:lasted|spanned|had) (?:the )?(longest|shortest)(?: period|duration|time)?",q)
    if m:
        rs=[interval(g,c) for c in choices]
        if None in rs:return None
        ds=[distance(a,b) for a,b in rs];v=(max if m[1]=="longest" else min)(ds)
        hits=[i for i,x in enumerate(ds) if x==v]
        if len(hits)==1:return hits[0],"r31_historical_duration_extreme",repr(tuple(sorted(zip(choices,rs)))),str(v)
    m=re.fullmatch(r"how many years (?:did (.+?) last|was the duration of (.+))",q)
    if m:
        s=m[1] or m[2];d=interval(g,s)
        if d:return result("r31_historical_duration",f"explicit interval {d}; no year zero",distance(*d),choices,units=("years",))
    m=re.fullmatch(r"which(?: of the following)?(?: (?:event|work|document|treaty|publication))? (?:occurred|took place|was published|was signed|was founded|was created) during (.+)",q)
    if m:
        d=interval(g,m[1]);dates=[g.date(c) for c in choices]
        if d is None or None in dates:return None
        hits=[i for i,v in enumerate(dates) if d[0]<=v<=d[1]]
        if len(hits)==1:return hits[0],"r31_historical_interval_membership",f"{d}; point years {sorted(dates)}",str(dates[hits[0]])
    return None
