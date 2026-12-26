# SPDX-License-Identifier: Apache-2.0
"""Explicit role composition: common value and bounded inverse hops."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb,term
from mmlu_r31n_role_queries import R,V,ROLES,VERBS,WH,KIND,BLOCK,out
def infer(q,choices):
    q=clean(q)
    if len(q)>800 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:has|had|shares|shared) (?:the )?same ({R}) as (.+)",q)
    if m:
        r=ROLES[m[1]];n=g.known(m[2]);vals=g.values(n,r) if n else ()
        if len(vals)!=1:return None
        ns=set(g.role_subjects(r,vals[0]))
        i=g.select(choices,ns)
        if i is not None:return i,"r31_shared_role_value",f"{n} and {choices[i]} share {r}={vals[0]}",term(choices[i])
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:was|is) (?:also )?(?:written|authored|composed|painted|created|designed) by (?:the )?(?:author|writer|creator|composer|artist|architect) of (.+)",q)
    if m:
        n=g.known(m[1]);vs=g.values(n,"creator") if n else ()
        # Multiple explicit inventor/author values are not assumed identical.
        ns=set.intersection(*(set(g.role_subjects("creator",v)) for v in vs)) if vs else set()
        if "also" in q and n:ns.discard(n)
        i=g.select(choices,ns)
        if i is not None:return i,"r31_shared_creator",f"{n} -> creator {vs} -> {choices[i]}",term(choices[i])
    m=re.fullmatch(rf"(?:what|which) (?:is|was|are|were) (?:the )?({R}) of (?:the )?{KIND} (?:in which|where) (.+?) ({V})",q)
    if m:
        r=ROLES[m[1]];n=g.known(m[2]);inner=VERBS[m[3]]
        # 'in which X is located' is a location projection, not reversed.
        if n and inner=="location" and (vs:=g.values(n,inner)) and len(vs)==1 and (a:=g.known(vs[0])):
            return out(g,choices,g.values(a,r),r,"r31_located_entity_join",f"{n} --{inner}--> {a} --{r}--> {g.values(a,r)}")
    return None
