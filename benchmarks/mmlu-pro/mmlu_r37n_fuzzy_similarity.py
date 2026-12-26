# SPDX-License-Identifier: Apache-2.0
"""Fuzzy Jaccard similarity."""
from mmlu_r37n_fuzzy_support import *
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,ds,t=r
    m=re.fullmatch(rf"what is the fuzzy jaccard similarity of ([a-z][a-z0-9_]*) and ([a-z][a-z0-9_]*)",t)
    if not m:return None
    a,b=ds[m[1]],ds[m[2]];den=sum(max(x,y) for x,y in zip(a,b))
    if not den:return None
    return result("r37_fuzzy_similarity","sum pointwise minima / sum pointwise maxima",sum(min(x,y) for x,y in zip(a,b))/den,choices,"rate")
