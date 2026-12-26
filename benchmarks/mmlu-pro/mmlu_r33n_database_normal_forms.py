# SPDX-License-Identifier: Apache-2.0
"""Classify BCNF/3NF under the full closure of declared dependencies."""
import re
from mmlu_model_support import clean
from mmlu_r33n_fd_support import read,subsets,close,keys
def infer(q,choices):
    data=read(q)
    if not data:return None
    u,fs,t=data
    m=re.fullmatch(r"assuming (?:the )?(?:relation is|schema is) in (?:first normal form|1nf),? (?:which(?: of the following)?|what) is (?:the )?(?:highest|strongest) (?:normal form|normalization level) (?:guaranteed|satisfied)",t)
    if not m:return None
    ks=keys(u,fs);prime=frozenset().union(*ks);bcnf=True;third=True;second=True
    for s in subsets(u):
        cl=close(s,fs);nontrivial=cl-s
        if nontrivial and cl!=u:
            bcnf=False
            if nontrivial-prime:third=False
        if any(s<k for k in ks) and (nontrivial-prime):second=False
    cls="bcnf" if bcnf else "3nf" if third else "2nf" if second else "1nf"
    labels={"bcnf":"bcnf","boyce-codd normal form":"bcnf","3nf":"3nf","third normal form":"3nf","2nf":"2nf","second normal form":"2nf","1nf":"1nf","first normal form":"1nf"}
    hits=[i for i,c in enumerate(choices) if labels.get(clean(c))==cls]
    if len(hits)==1:return hits[0],"r33_normal_form_closure",f"keys {ks}; BCNF={bcnf}; 3NF={third}; 2NF={second}",cls
    return None
