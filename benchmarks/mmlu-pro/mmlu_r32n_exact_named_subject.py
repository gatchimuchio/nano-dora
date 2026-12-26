# SPDX-License-Identifier: Apache-2.0
"""A named subject is an identity, not the polarity of the question."""
import re
from mmlu_model_support import clean
from mmlu_semantic_features import witness
from mmlu_r30n_semantic_rewrite import converted,rewrite
from mmlu_r32n_kb import kb,R,ROLES,term
def infer(q,choices):
    q=clean(q);g=kb()
    # The exact name may contain 'false', 'no', or 'not'; the interrogative
    # operation is separately recognized and never derived from name tokens.
    m=re.fullmatch(r"(?:what (?:is|are)|define|which(?: of the following)? (?:best |most accurately )?(?:defines|describes)) (.+)",q)
    if m:
        n=g.known(m[1])
        if n:
            rows=[]
            for i,c in enumerate(choices):
                ws=tuple((d,w) for d,r in g.concepts.get(n,()) if (w:=witness(rewrite(c),converted(r))))
                if ws:rows.append((i,ws))
            if len(rows)==1:
                i,w=rows[0];return i,"r32_exact_subject_definition",f"{n}: {w}",n
    m=re.fullmatch(rf"(?:what|which) (?:is|are|was|were) (?:the )?({R}) (?:of|for) (.+)",q)
    if m:
        s=g.known(m[2]);r=ROLES[m[1]]
    else:
        m=re.fullmatch(r"(?:what (?:causes|produces)|what is responsible for) (.+)",q)
        if not m:return None
        # Do not equate a cause with a product or general responsibility.
        if not q.startswith("what causes "):return None
        s=g.known(m[1]);r="cause"
    if not s:return None
    vs=g.step(s,r);i=g.select_values(choices,vs,r)
    if i is not None:return i,"r32_exact_subject_role",f"{s} --{r}--> {vs}",term(choices[i])
    return None
