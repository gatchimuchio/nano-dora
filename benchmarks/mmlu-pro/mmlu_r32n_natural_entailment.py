# SPDX-License-Identifier: Apache-2.0
"""Exhaustive countermodel reasoning over complete explicit prose premises."""
import re
from mmlu_model_support import clean
from mmlu_r32n_logic_language import parse,parse_premises,consistent_worlds,truth
MODES=r"must be true|necessarily follows|follows logically|is entailed|must follow|must be false|cannot be true|could be true|is possible"
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"(?:premises|assumptions|given(?: the following)?(?: premises)?|facts)\s*:\s*(.+)[.;]\s*which(?: one)?(?: of the following)?(?: (?:statement|conclusion|proposition))? ({MODES})",q)
    if not m:return None
    ps=parse_premises(m[1]);ts=tuple(parse(x) for x in choices)
    if not ps or None in ts:return None
    try:ws=consistent_worlds(ps,ts)
    except ValueError:return None
    if not ws:return None
    rows=[]
    for i,t in enumerate(ts):
        vs=[truth(t,w) for w in ws]
        ok=any(vs) if m[2] in ("could be true","is possible") else not any(vs) if m[2] in ("must be false","cannot be true") else all(vs)
        if ok:rows.append(i)
    if len(rows)==1:return rows[0],"r32_natural_entailment",f"{len(ws)} complete premise-consistent valuations; {m[2]}",repr(ts[rows[0]])
    return None
