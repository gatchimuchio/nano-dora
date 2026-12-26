# SPDX-License-Identifier: Apache-2.0
"""Finite Dempster-Shafer belief mass, exact independent-source combination."""
import re
from fractions import Fraction as F
from collections import defaultdict
from mmlu_model_support import clean,result
from mmlu_r35n_logic_support import names,NAME,bind_bool,bind_text
from mmlu_r36n_criteria_support import NUM
from mmlu_r34n_constraints import guarded
def mass(raw,frame):
    d={}
    for s in raw.split(";"):
        m=re.fullmatch(rf"\s*(\{{[^{{}}]+\}})=({NUM})\s*",s)
        if not m:raise ValueError("mass syntax")
        k=names(m[1]);v=F(m[2])
        if not k or not k<=frame or k in d or v<0 or v>1:raise ValueError("mass domain")
        d[k]=v
    if not 1<=len(d)<=64 or sum(d.values())!=1:raise ValueError("normalized mass")
    return d
def read(q):
    m=re.fullmatch(r"belief mass: frame=(\{[^{}]+\}); masses: (.+)\. (.+)",clean(q))
    if not m:return None
    f=names(m[1])
    if not 1<=len(f)<=12:raise ValueError("frame size")
    return f,mass(m[2],f),m[3]
def read_two(q):
    m=re.fullmatch(r"independent evidence sources: frame=(\{[^{}]+\}); source a: (.+?); source b: (.+)\. (.+)",clean(q))
    if not m:return None
    f=names(m[1])
    if not 1<=len(f)<=12:raise ValueError("frame")
    return f,mass(m[2],f),mass(m[3],f),m[4]
def bel(d,s):return sum(v for k,v in d.items() if k<=s)
def pl(d,s):return sum(v for k,v in d.items() if k&s)
def pignistic(d,x):return sum(v/len(k) for k,v in d.items() if x in k)
def combination(a,b):
    out=defaultdict(F)
    for i,x in a.items():
        for j,y in b.items():out[i&j]+=x*y
    return out
def norm_comb(out):
    k=out.get(frozenset(),0)
    if k==1:raise ValueError("total conflict")
    return {s:v/(1-k) for s,v in out.items() if s}
