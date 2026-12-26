# SPDX-License-Identifier: Apache-2.0
"""Lossless binary decomposition by shared-key closure criterion."""
import re
from mmlu_r33n_fd_support import read,attrs,close
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean
def check(raw,u,fs):
    m=re.fullmatch(r"(\{[^{}]+\})\s*(?:,|and|;)\s*(\{[^{}]+\})",clean(raw))
    if not m:return None
    a,b=attrs(m[1]),attrs(m[2])
    if not a or not b or a==u or b==u or a|b!=u:return None
    known=close(a&b,fs)
    return a<=known or b<=known
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,fs,t=r
    m=re.fullmatch(r"which(?: of the following)? (?:binary )?decomposition is (lossless|lossy)(?: join)?",t)
    if not m:return None
    vs=[check(c,u,fs) for c in choices]
    if None in vs:return None
    hits=[i for i,v in enumerate(vs) if v==(m[1]=="lossless")]
    if len(hits)==1:return hits[0],"r34_fd_lossless_join",f"closure of pairwise intersection determines one component; flags {vs}",clean(choices[hits[0]])
    return None
