# SPDX-License-Identifier: Apache-2.0
"""Finite two-player normal-form games with explicit payoff pairs."""
import re
from fractions import Fraction
from mmlu_model_support import clean
from mmlu_r35n_logic_support import NAME,names
NUM=r"[-+]?\d{1,12}(?:/\d{1,12}|\.\d{1,12})?"
def read(q):
    m=re.fullmatch(r"normal-form game: rows=(\{[^{}]+\}); columns=(\{[^{}]+\}); payoffs: (.+)\. (.+)",clean(q))
    if not m:return None
    rs,cs=names(m[1]),names(m[2])
    if not 1<=len(rs)<=20 or not 1<=len(cs)<=20:raise ValueError("game size")
    d={}
    for x in re.split(r"\s*;\s*",m[3]):
        a=re.fullmatch(rf"({NAME}),({NAME})\s*=\s*\(({NUM}),\s*({NUM})\)",x)
        if not a or (a[1],a[2]) in d:raise ValueError("payoff")
        d[a[1],a[2]]=Fraction(a[3]),Fraction(a[4])
    if set(d)!={(a,b) for a in rs for b in cs}:raise ValueError("incomplete payoff matrix")
    return rs,cs,d,m[4]
def pair_choices(choices,valid,rule,trace):
    hits=[]
    for i,c in enumerate(choices):
        s=clean(c)
        if s.startswith("(") and s.endswith(")"):s=s[1:-1]
        m=re.fullmatch(rf"({NAME}),\s*({NAME})",s)
        if m and m.groups() in valid:hits.append(i)
    if len(hits)==1:return hits[0],rule,trace,clean(choices[hits[0]])
