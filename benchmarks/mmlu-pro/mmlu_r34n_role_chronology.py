# SPDX-License-Identifier: Apache-2.0
"""Chronological order of explicit point-date roles among named subjects."""
import re
from mmlu_model_support import clean
from mmlu_r34n_kb import kb,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(r"which sequence puts the following in (chronological|reverse chronological) order by (year|starting year|ending year|publication year): (.+)",q)
    if not m:return None
    g=kb();r={"year":"year","starting year":"start_year","ending year":"end_year","publication year":"year"}[m[2]]
    ns=tuple(g.known(x) for x in m[3].split(";"))
    if not 2<=len(ns)<=10 or not all(ns) or len(set(ns))!=len(ns):return None
    ds=[g.date(n,r) for n in ns]
    if None in ds or len(set(ds))!=len(ds):return None
    order=tuple(n for _,n in sorted(zip(ds,ns),reverse=m[1].startswith("reverse")))
    hits=[i for i,c in enumerate(choices) if tuple(g.known(x) for x in clean(c).split(";"))==order]
    if len(hits)==1:return hits[0],"r34_explicit_date_order",f"{list(zip(ns,ds))}; {r}",repr(order)
    return None
