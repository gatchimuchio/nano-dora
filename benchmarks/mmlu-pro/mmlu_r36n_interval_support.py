# SPDX-License-Identifier: Apache-2.0
"""Qualitative Allen relations and exact continuous interval endpoints."""
import re
from fractions import Fraction as F
from mmlu_r35n_logic_support import NAME
from mmlu_r36n_criteria_support import NUM
from mmlu_model_support import clean
REL=("before","meets","overlaps","starts","during","finishes","equals","after","met by","overlapped by","started by","contains","finished by")
INV=dict(zip(REL,("after","met by","overlapped by","started by","contains","finished by","equals","before","meets","overlaps","starts","during","finishes")))
def relation(a,b):
    s,e=a;t,u=b
    if e<t:return "before"
    if e==t:return "meets"
    if s<t<e<u:return "overlaps"
    if s==t and e<u:return "starts"
    if t<s<e<u:return "during"
    if t<s and e==u:return "finishes"
    if s==t and e==u:return "equals"
    return INV[relation(b,a)]
def read(q):
    m=re.fullmatch(r"continuous intervals: (.+)\. (.+)",clean(q))
    if not m:return None
    d={}
    for row in m[1].split(";"):
        a=re.fullmatch(rf"\s*({NAME})=\[({NUM}),\s*({NUM})\)\s*",row)
        if not a or a[1] in d:raise ValueError("interval")
        s,e=F(a[2]),F(a[3])
        if s>=e:raise ValueError("positive duration")
        d[a[1]]=s,e
    if not 1<=len(d)<=100:raise ValueError("interval count")
    return d,m[2]
def union(d):
    out=[]
    for a,b in sorted(d):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return tuple(out)
