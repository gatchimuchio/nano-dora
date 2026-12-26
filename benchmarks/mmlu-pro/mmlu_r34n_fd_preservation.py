# SPDX-License-Identifier: Apache-2.0
"""Dependency preservation under decomposition by projected closures."""
import re
from mmlu_r33n_fd_support import read,attrs,close
from mmlu_r34n_constraints import guarded
from mmlu_model_support import clean
def preserve(u,fs,parts):
    if not parts or set().union(*parts)!=set(u) or any(not p or not p<u for p in parts):return None
    for a,b in fs:
        seen=set(a)
        for _ in range(len(u)+1):
            n=set(seen)
            for p in parts:n.update(close(seen&p,fs)&p)
            if n==seen:break
            seen=n
        if not b<=seen:return False
    return True
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    u,fs,t=r
    if t not in ("which decomposition preserves every functional dependency","which decomposition is dependency preserving","which decomposition is not dependency preserving"):return None
    hits=[]
    for i,c in enumerate(choices):
        c=clean(c)
        if not re.fullmatch(r"\{[^{}]+\}(?:\s*(?:,|;|and)\s*\{[^{}]+\}){1,7}",c):return None
        parts=[attrs(x) for x in re.findall(r"\{[^{}]+\}",c)]
        if None in parts or len(parts)!=len(set(parts)):return None
        v=preserve(u,fs,parts)
        if v is None:return None
        if v!=("not" in t):hits.append(i)
    if len(hits)==1:return hits[0],"r34_fd_projection_preservation","iterate projected closures for every original dependency",clean(choices[hits[0]])
    return None
