# SPDX-License-Identifier: Apache-2.0
"""Pure strategy security level (not mixed-strategy minimax)."""
import re
from mmlu_r34n_constraints import guarded
from mmlu_r35n_game_matrix import read
from mmlu_r35n_logic_support import bind_text
from mmlu_model_support import result
@guarded
def infer(q,choices):
    r=read(q)
    if not r:return None
    rs,cs,d,t=r
    m=re.fullmatch(r"(what is the pure security level|which action maximizes the minimum payoff) (?:of|for) the (row|column) player",t)
    if not m:return None
    sc={a:min(d[a,b][0] for b in cs) for a in rs} if m[2]=="row" else {b:min(d[a,b][1] for a in rs) for b in cs}
    v=max(sc.values());tr="maximize minimum own payoff across opponent pure actions"
    if m[1].startswith("what"):return result("r35_game_security_level",tr,v,choices)
    return bind_text(choices,{a for a,x in sc.items() if x==v},"r35_game_security_action",tr)
