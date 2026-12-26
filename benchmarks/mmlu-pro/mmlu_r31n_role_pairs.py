# SPDX-License-Identifier: Apache-2.0
"""Structured pair/triple alternatives verified against typed facts."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb,term
from mmlu_r31n_role_queries import R,ROLES,WH,KIND,BLOCK
def pieces(s):
    # Only explicit tuple delimiters; a hyphen within a word is not a pair.
    xs=re.split(r"\s*(?:[:;]| → | -> | — | – | - |\s+is paired with\s+)\s*",s.strip())
    if len(xs)==1 and s.strip().startswith("(") and s.strip().endswith(")"):
        xs=re.split(r"\s*,\s*",s.strip()[1:-1])
    return tuple(term(x) for x in xs)
def infer(q,choices):
    q=clean(q)
    if re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: (?:pair|combination|matching|option|pairing))? (?:correctly matches|correctly pairs|matches|pairs) (?:a |an |the )?{KIND} (?:with|to) its ({R})(?: and ({R}))?",q)
    if not m:m=re.fullmatch(rf"{WH}(?: (?:pair|combination|matching|option|pairing))? (?:is|are) (?:a |the )?correct (?:{KIND})[- ]({R}) (?:pair|match|combination)",q)
    if not m:return None
    rels=tuple(ROLES[x] for x in m.groups() if x is not None)
    if not rels or len(set(rels))!=len(rels):return None
    rs=[]
    for i,c in enumerate(choices):
        p=pieces(c)
        if len(p)!=len(rels)+1 or not all(p):return None
        n=g.known(p[0])
        if n and all(g.role_holds(n,r,v) for r,v in zip(rels,p[1:])):
            rs.append((i,n,p[1:]))
    if len(rs)==1:
        i,n,vals=rs[0];return i,"r31_typed_pair_match",f"{n}: {tuple(zip(rels,vals))}",term(choices[i])
    return None
