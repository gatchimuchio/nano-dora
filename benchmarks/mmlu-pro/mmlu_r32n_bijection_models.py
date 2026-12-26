# SPDX-License-Identifier: Apache-2.0
"""Complete one-to-one matching worlds, not greedy association."""
from itertools import permutations
import re
from mmlu_model_support import clean,result
from mmlu_r30n_group_csp import LIST,NAME,names
def condition(s,people,objects):
    s=clean(s)
    m=re.fullmatch(rf"({NAME}) (?:is assigned to|is matched to|has|gets|is given|must receive) (not )?({NAME})",s)
    if m and m[1] in people and m[3] in objects:
        return lambda d:(d[m[1]]==m[3])!=bool(m[2])
    m=re.fullmatch(rf"({NAME}) (?:does|must) not (?:get|receive|have) ({NAME})",s)
    if m and m[1] in people and m[2] in objects:return lambda d:d[m[1]]!=m[2]
    m=re.fullmatch(rf"if ({NAME}) (?:gets|has|is matched to) ({NAME}),? then ({NAME}) (?:gets|has|is matched to) (not )?({NAME})",s)
    if m and m[1] in people and m[3] in people and m[2] in objects and m[5] in objects:
        return lambda d:d[m[1]]!=m[2] or ((d[m[3]]==m[5])!=bool(m[4]))
    m=re.fullmatch(rf"either ({NAME}) (?:gets|has) ({NAME}) or ({NAME}) (?:gets|has) ({NAME})(,? but not both)?",s)
    if m and m[1] in people and m[3] in people and m[2] in objects and m[4] in objects:
        return lambda d:((d[m[1]]==m[2])!=(d[m[3]]==m[4])) if m[5] else ((d[m[1]]==m[2]) or (d[m[3]]==m[4]))
    return None
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(rf"({LIST}) (?:are|must be) (?:assigned|matched|paired) one-to-one (?:to|with) ({LIST})[.;:]\s*(.+)[.;]\s*(.+)",q)
    if not m:return None
    ps,os=names(m[1]),names(m[2])
    if not ps or not os or len(ps)!=len(os) or set(ps)&set(os) or len(ps)>8:return None
    fs=[condition(s,ps,os) for s in re.split(r"\s*[.;]\s*",m[3])]
    if not 1<=len(fs)<=25 or None in fs:return None
    worlds=[]
    for row in permutations(os):
        w=dict(zip(ps,row))
        if all(f(w) for f in fs):worlds.append(w)
    if not worlds:return None
    t=m[4]
    if t in ("how many matchings are possible","how many assignments are possible","how many bijections are possible"):
        return result("r32_bijection_count",f"{len(worlds)} admissible bijections",len(worlds),choices)
    x=re.fullmatch(rf"(?:what|which(?: item)?) (?:does|must) ({NAME}) (?:get|receive|have)",t)
    if x and x[1] in ps:
        vs={w[x[1]] for w in worlds};hits=[i for i,c in enumerate(choices) if clean(c) in vs]
        if len(vs)==len(hits)==1:return hits[0],"r32_bijection_fixed",f"{len(worlds)} complete assignments",next(iter(vs))
    x=re.fullmatch(r"which(?: of the following)?(?: (?:statement|assignment|matching))? (must be true|could be true|cannot be true|must be false|is possible)",t)
    if not x:return None
    hits=[]
    for i,c in enumerate(choices):
        f=condition(c,ps,os)
        if f is None:return None
        vs=[f(w) for w in worlds]
        ok=all(vs) if x[1]=="must be true" else not any(vs) if x[1] in ("cannot be true","must be false") else any(vs)
        if ok:hits.append(i)
    if len(hits)==1:return hits[0],"r32_bijection_modal",f"{len(worlds)} admissible bijections; {x[1]}",clean(choices[hits[0]])
    return None
