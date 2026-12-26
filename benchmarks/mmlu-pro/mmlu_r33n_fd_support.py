# SPDX-License-Identifier: Apache-2.0
"""Finite attribute closure under explicitly supplied functional dependencies."""
import re
from itertools import combinations
from mmlu_model_support import clean
N=r"[a-z][a-z0-9_]{0,15}"
def attrs(s):
    s=s.strip()
    if s=="{}":return frozenset()
    if s.startswith("{") and s.endswith("}"):s=s[1:-1]
    xs=tuple(x.strip() for x in s.split(","))
    if not 1<=len(xs)<=12 or len(set(xs))!=len(xs) or not all(re.fullmatch(N,x) for x in xs):return None
    return frozenset(xs)
def fd(s,u):
    m=re.fullmatch(r"(.+?)\s*(?:->|→)\s*(.+)",s.strip())
    if not m:return None
    a,b=attrs(m[1]),attrs(m[2])
    if a is None or not b or not (a|b)<=u:return None
    return a,b
def read(q):
    m=re.fullmatch(r"(?:attributes|relation schema)\s*:\s*(.+?)[.;]\s*(?:functional dependencies|dependencies|fds)\s*:\s*(.+)[.;]\s*(.+)",clean(q))
    if not m:return None
    u=attrs(m[1])
    if not u:return None
    fs=tuple(fd(p,u) for p in re.split(r"\s*;\s*",m[2]))
    if not fs or len(fs)>20 or None in fs:return None
    return u,fs,m[3]
def close(s,fs):
    known=set(s)
    for _ in range(13):
        prev=len(known)
        for a,b in fs:
            if a<=known:known.update(b)
        if len(known)==prev:return frozenset(known)
    raise ValueError("closure budget")
def subsets(u):
    names=sorted(u)
    for k in range(len(u)+1):
        for r in combinations(names,k):yield frozenset(r)
def keys(u,fs):
    found=[]
    for s in subsets(u):
        if any(k<=s for k in found):continue
        if close(s,fs)==u:found.append(s)
    return tuple(found)
