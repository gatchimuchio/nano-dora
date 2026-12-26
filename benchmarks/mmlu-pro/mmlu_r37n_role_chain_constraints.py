# SPDX-License-Identifier: Apache-2.0
"""Finite directed role path plus an explicit terminal-role condition."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,R,ROLES,term
from mmlu_r34n_constraints import guarded
@guarded
def infer(q,choices):
    q=clean(q);m=re.fullmatch(rf"starting from (.+?), follow (?:the )?({R}) then (?:the )?({R}); which reached entity has (?:the )?({R}) (?:of|equal to) (.+)",q)
    if not m:return None
    g=kb();n=g.known(m[1]);r,s,t=(ROLES[x] for x in m.groups()[1:4])
    if not n or not g.resolve(m[5]):return None
    paths=g.chain(n,((r,False),(s,False)))
    vs={path[-1] for path in paths if g.role_holds(path[-1],t,m[5])}
    i=g.select_values(choices,vs)
    if i is not None:return i,"r37_role_chain_constraint",f"explicit directed paths {paths}; terminal {t}={m[5]}",term(choices[i])
