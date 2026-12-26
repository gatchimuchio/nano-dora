# SPDX-License-Identifier: Apache-2.0
"""Directional role frames with exact nominal/infinitival equivalence."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,term
from mmlu_r30n_relation import ROLES as BASE,VERBS as VBASE,WH,KIND,alt
ROLES={**BASE,"role in the system":"function","job":"function","primary task":"function","main task":"function","purpose served":"function","intended function":"function","defining characteristic":"characteristic","defining property":"characteristic","main characteristic":"characteristic","characteristic":"characteristic","attribute":"characteristic","part":"component","part of":"part of","direction":"direction","drainage":"drainage","home country":"origin","country of origin":"origin","original language":"language","historical era":"era","date":"year"}
VERBS={**VBASE,"is characterized by":"characteristic","is distinguished by":"characteristic","is a component of":"part of","is part of":"part of","is a part of":"part of","has as its purpose":"function","has as its function":"function","is intended to":"function","is designed to":"function","is designed for":"function","was originally written in":"language","was originally composed in":"language"}
R,V=alt(ROLES),alt(VERBS)
BLOCK=r"\b(?:not|except|never|least|incorrect|false|unless|rather than|instead of|could have|might have)\b"
def out(g,choices,vs,r,tag,trace):
    i=g.role_select(choices,vs,r)
    if i is not None:return i,tag,trace,term(choices[i])
    return None
def infer(q,choices):
    q=clean(q).strip(" :")
    if len(q)>800 or re.search(BLOCK,q):return None
    g=kb()
    for f in (
        rf"{WH}(?: (?:statement|description|explanation))? (?:best |most accurately |correctly )?(?:describes|states|explains|identifies|expresses) (?:the )?({R}) (?:of|for) (.+)",
        rf"(?:what|which) (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",
        rf"(.+?) (?:has|had) (?:the )?({R}) (?:of|of which of the following)?",
    ):
        m=re.fullmatch(f,q)
        if m:
            role,subject=(m[2],m[1]) if f.startswith("(.+") else (m[1],m[2])
            r=ROLES[role];n=g.known(subject)
            if n and (vs:=g.values(n,r)):return out(g,choices,vs,r,"r37_role_nominal_projection",f"{n} --{r}--> {vs}")
    m=re.fullmatch(r"(?:what (?:does|did|do) (.+?) do|what (?:is|are) (.+?) (?:used|designed|intended) for|why is (.+?) used)",q)
    if m:
        subject=next(x for x in m.groups() if x);n=g.known(subject)
        if n and (vs:=g.values(n,"function")):return out(g,choices,vs,"function","r37_function_action_projection",f"{n} --function--> {vs}")
    m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (.+)",q)
    if m:
        r=VERBS[m[1]];ns=g.role_subjects(r,m[2])
        i=g.select(choices,ns)
        if i is not None:return i,"r37_relation_inverse_phrase",f"{r}={m[2]}; subjects {ns}",term(choices[i])
    return None
