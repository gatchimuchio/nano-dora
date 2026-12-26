# SPDX-License-Identifier: Apache-2.0
"""Possessive, interrogative, explicit role-value and inverse queries."""
import re
from mmlu_model_support import clean
from mmlu_r32n_kb import kb,R,V,ROLES,VERBS,WH,KIND,term
from mmlu_r32n_role_paths import BLOCK
from mmlu_semantic_queries import project
from mmlu_r31n_joint_ontology import diagnostic
def answer(g,choices,values,r,trace,law):
    i=g.select_values(choices,values,r)
    if i is not None:return i,law,trace,term(choices[i])
    return None
def infer(q,choices):
    q=clean(q)
    if len(q)>900 or re.search(BLOCK,q):return None
    g=kb()
    for pat,flip in (
        (rf"{WH}(?: {KIND})? (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",False),
        (rf"{WH} (?:is|are|was|were) (.+?)'s ({R})",True),
        (rf"(?:the )?({R}) (?:of|for) (.+?) (?:is|are|was|were)(?: __+| which of the following)?",False),
        (rf"{WH} (?:best |most accurately |correctly )?(?:states|describes|gives|expresses|identifies) (?:the )?({R}) (?:of|for) (.+)",False),
    ):
        m=re.fullmatch(pat,q)
        if m:
            role,s=(m[2],m[1]) if flip else (m[1],m[2]);n=g.known(s)
            if n:
                r=ROLES[role];vs=g.step(n,r)
                if vs:return answer(g,choices,vs,r,f"{n} --{r}--> {vs}","r32_explicit_role")
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:has|had|have) (.+?) as (?:its|their|the) ({R})",q)
    if m:
        r=ROLES[m[2]];ns=g.step(m[1],r,True)
        if ns:return answer(g,choices,ns,None,f"{r}={m[1]} -> {ns}","r32_role_value_inverse")
    m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (.+)",q)
    if m:
        r=VERBS[m[1]];ns=g.step(m[2],r,True)
        if ns:return answer(g,choices,ns,None,f"{r}={m[2]} -> {ns}","r32_role_verb_inverse")
    query=project(q)
    if query and query.mode=="diagnose":return diagnostic(query.target,choices,g)
    return None
