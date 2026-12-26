# SPDX-License-Identifier: Apache-2.0
"""Recognize Boolean normal forms structurally, with truth-equivalent conversion."""
import re
from mmlu_model_support import clean
from mmlu_r31n_logic_ast import parse,truth,worlds
def literal(t):return t[0]=="var" or (t[0]=="not" and t[1][0]=="var")
def flatten(t,op):
    return (*flatten(t[1],op),*flatten(t[2],op)) if t[0]==op else (t,)
def is_form(t,form):
    outer,inner=("and","or") if form=="cnf" else ("or","and")
    return all(all(literal(x) for x in flatten(c,inner)) for c in flatten(t,outer))
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:which(?: of the following)?(?: (?:formula|expression))? is (?:an? )?(?:equivalent )?(conjunctive normal form|disjunctive normal form|cnf|dnf) (?:of|for)|express) (.+)",q)
    if not m or not m[1]:return None
    mode="cnf" if m[1] in ("conjunctive normal form","cnf") else "dnf"
    t=parse(m[2]);cs=tuple(parse(c) for c in choices)
    if t is None or None in cs:return None
    try:ws=worlds((t,*cs))
    except ValueError:return None
    expected=[truth(t,w) for w in ws]
    hits=[i for i,c in enumerate(cs) if is_form(c,mode) and [truth(c,w) for w in ws]==expected]
    if len(hits)==1:return hits[0],"r32_normal_form_equivalence",f"{mode}; equivalent across {len(ws)} complete valuations",repr(cs[hits[0]])
    return None
