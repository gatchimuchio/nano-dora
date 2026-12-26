# SPDX-License-Identifier: Apache-2.0
"""Evaluate formal formulas under fully specified valuations."""
import re
from mmlu_r31n_logic_ast import parse,valuation,truth,variables
from mmlu_model_support import clean
def infer(q,choices):
    q=" ".join(q.strip().rstrip("?.").split())
    m=re.fullmatch(r"(?:given|assume|let|if)\s+(.+?)[.;,]\s*(?:evaluate|what is the truth value of|determine the truth value of)\s+(.+)",q,re.I)
    if not m:return None
    w=valuation(m[1]);t=parse(m[2])
    if w is None or t is None or not variables(t)<=set(w):return None
    val=truth(t,w);wanted={"true","t","1"} if val else {"false","f","0"}
    hits=[i for i,c in enumerate(choices) if clean(c) in wanted]
    if len(hits)==1:return hits[0],"r31_symbolic_valuation",f"{repr(t)} under {sorted(w.items())}",str(val).lower()
    return None
