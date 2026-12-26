# SPDX-License-Identifier: Apache-2.0
"""Classify directional logical conditions by testing both implications."""
import re
from mmlu_model_support import clean
from mmlu_r32n_logic_language import parse,parse_premises,consistent_worlds,truth
CLASSES={
 "necessary but not sufficient":(False,True),"necessary only":(False,True),
 "sufficient but not necessary":(True,False),"sufficient only":(True,False),
 "necessary and sufficient":(True,True),"both necessary and sufficient":(True,True),
 "neither necessary nor sufficient":(False,False),
}
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:premises|assumptions|given(?: the following)?(?: premises)?)\s*:\s*(.+)[.;]\s*(?:what is the logical relationship between|classify) (.+?) (?:as a condition for|relative to) (.+)",q)
    if not m:return None
    ps=parse_premises(m[1]);a,b=parse(m[2]),parse(m[3])
    if not ps or a is None or b is None:return None
    try:ws=consistent_worlds(ps,(a,b))
    except ValueError:return None
    if not ws:return None
    vals=tuple((truth(a,w),truth(b,w)) for w in ws)
    if not any(x for x,y in vals) or not any(y for x,y in vals):return None
    relation=(not any(x and not y for x,y in vals),not any(y and not x for x,y in vals))
    cs=[CLASSES.get(clean(c)) for c in choices]
    if None in cs:return None
    hits=[i for i,c in enumerate(cs) if c==relation]
    if len(hits)==1:return hits[0],"r32_condition_relation",f"both implications evaluated across {len(ws)} valuations",repr(relation)
    return None
