# SPDX-License-Identifier: Apache-2.0
"""Approval voting with explicit candidate universe and weighted ballots."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_logic_support import names,NAME,bind_text
from mmlu_model_support import clean,result
@guarded
def infer(q,choices):
    m=re.fullmatch(r"approval election: candidates=(\{[^{}]+\}); ballots: (.+)\. (.+)",clean(q))
    if not m:return None
    ns=names(m[1])
    if not 2<=len(ns)<=20:return None
    totals=dict.fromkeys(ns,0);seen=set()
    for s in m[2].split(";"):
        a=re.fullmatch(r"\s*(\d{1,8})\s*:\s*(\{[^{}]*\})\s*",s)
        if not a:return None
        n=int(a[1]);vs=names(a[2])
        if not n or not vs<=ns or vs in seen:return None
        seen.add(vs)
        for v in vs:totals[v]+=n
    tr="add ballot multiplicities for every explicitly approved candidate"
    if m[3] in ("who wins under approval voting","which candidate wins under approval voting"):
        w=[x for x,v in totals.items() if v==max(totals.values())]
        if len(w)==1:return bind_text(choices,{w[0],"candidate "+w[0]},"r35_election_approval",tr)
    a=re.fullmatch(rf"what is the approval score of ({NAME})",m[3])
    if a and a[1] in totals:return result("r35_election_approval_score",tr,totals[a[1]],choices)
