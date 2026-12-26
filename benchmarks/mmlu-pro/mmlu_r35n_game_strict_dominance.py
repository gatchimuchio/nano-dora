# SPDX-License-Identifier: Apache-2.0
"""Strict pure-strategy dominance for either player."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read
from mmlu_r35n_logic_support import NAME,bind_text,bind_bool
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    m=re.fullmatch(rf"does ({NAME}) strictly dominate ({NAME}) for the (row|column) player",t)
    n=re.fullmatch(r"which action is strictly dominant for the (row|column) player",t)
    if not (m or n):return None
    row=(m[3] if m else n[1])=="row"
    own,other=(rs,cs) if row else (cs,rs)
    payoff=(lambda a,b:d[a,b][0]) if row else (lambda a,b:d[b,a][1])
    def dom(a,b):return a!=b and all(payoff(a,x)>payoff(b,x) for x in other)
    tr="strictly greater own payoff against every opposing pure strategy"
    if m and {m[1],m[2]}<=own:return bind_bool(choices,dom(m[1],m[2]),"r35_game_strict_dominance",tr)
    if n:return bind_text(choices,{a for a in own if all(dom(a,b) for b in own if b!=a)},"r35_game_strict_dominant",tr)
