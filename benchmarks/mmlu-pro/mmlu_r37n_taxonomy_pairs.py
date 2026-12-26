# SPDX-License-Identifier: Apache-2.0
"""Explicit class/instance pairing and common-parent constraints."""
import re
from mmlu_model_support import clean
from mmlu_r37n_kb import kb,term
from mmlu_r31n_role_queries import WH,KIND,BLOCK
from mmlu_r31n_role_pairs import pieces
def infer(q,choices):
    q=clean(q)
    if len(q)>700 or re.search(BLOCK,q):return None
    g=kb()
    m=re.fullmatch(rf"{WH}(?: (?:pair|match|combination|pairing))? (?:correctly matches|correctly pairs|matches|pairs) (?:an? |the )?(?:concept|term|instance|example|entity|object|item|member|process) (?:with|to) its (?:class|category|type|parent class|group|family)",q)
    if m:
        rows=[]
        for i,c in enumerate(choices):
            p=pieces(c)
            if len(p)!=2:return None
            if path:=g.path(p[0],p[1]):rows.append((i,path))
        if len(rows)==1:
            i,p=rows[0];return i,"r37_classification_pair"," -> ".join(p),term(choices[i])
    m=re.fullmatch(rf"{WH}(?: (?:pair|combination|two))? (?:are|is|contains) (?:both )?(?:members|examples|instances|types|subtypes) of (.+)",q)
    if m:
        rows=[]
        for i,c in enumerate(choices):
            ps=re.split(r"\s*(?:,|;| and )\s*",clean(c))
            if len(ps)!=2:return None
            # Two spellings of one canonical concept do not form a pair
            # of distinct members. Unknown names contribute no witness.
            n,k=map(g.known,ps)
            if not n or not k or n==k:continue
            a,b=(g.path(s,m[1]) for s in (n,k))
            if a and b:rows.append((i,a,b))
        if len(rows)==1:
            i,a,b=rows[0];return i,"r37_common_class_pair",repr((a,b)),term(choices[i])
    return None
