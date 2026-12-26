# SPDX-License-Identifier: Apache-2.0
"""Verify recommendation-specific incentive inequalities for a correlated equilibrium."""
import re
from fractions import Fraction as F
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read,NUM
from mmlu_r35n_logic_support import NAME,bind_bool
from mmlu_model_support import clean
@guarded
def infer(q,choices):
    m=re.fullmatch(r"(.+?)\. correlation device: (.+?)\. is this a correlated equilibrium",clean(q))
    if not m:return None
    r=read(m[1]+". verify")
    if not r:return None
    rs,cs,d,_=r;p={}
    for raw in m[2].split(";"):
        a=re.fullmatch(rf"\s*({NAME}),({NAME})\s*=\s*({NUM})\s*",raw)
        if not a or (a[1],a[2]) not in d or (a[1],a[2]) in p:return None
        p[a[1],a[2]]=F(a[3])
    if set(p)!=set(d) or any(v<0 for v in p.values()) or sum(p.values())!=1:return None
    row=all(sum(p[a,b]*(d[a,b][0]-d[x,b][0]) for b in cs)>=0 for a in rs for x in rs)
    col=all(sum(p[a,b]*(d[a,b][1]-d[a,y][1]) for a in rs)>=0 for b in cs for y in cs)
    return bind_bool(choices,row and col,"r35_game_correlated_equilibrium","all recommendation-specific expected own payoff differences against unilateral deviations are nonnegative")
