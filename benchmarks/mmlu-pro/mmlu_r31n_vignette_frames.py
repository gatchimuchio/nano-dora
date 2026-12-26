# SPDX-License-Identifier: Apache-2.0
"""Subject-bounded case descriptions and natural diagnostic frames."""
import re
from mmlu_model_support import clean
from mmlu_r31n_joint_ontology import diagnostic
from mmlu_r31n_role_queries import WH,KIND,BLOCK
SUB=r"(?:a|an|the) ([a-z][a-z-]*(?: [a-z][a-z-]*){0,3})"
VERB=r"(?:is|are|was|were|has|have|had|does|did|uses|used|contains|conducts|conducted|finds|found|reports|reported|observes|observed|experiences|experienced|performs|performed|provides|provided|chooses|chose|asks|asked|gives|gave|reduces|produces|stores|studies)"
def span(s):
    parts=re.split(r"\.\s+",s)
    if len(parts)==1:return s
    if not 2<=len(parts)<=5:return None
    m=re.match(rf"{SUB} {VERB}\b",parts[0])
    if not m:return None
    subject=m[1];resolved=[parts[0]]
    for p in parts[1:]:
        if not re.match(rf"(?:it|he|she|they|the same {re.escape(subject)}|the {re.escape(subject)}) {VERB}\b",p):return None
        resolved.append(p)
    return ". ".join(resolved)
def infer(q,choices):
    q=clean(q)
    if len(q)>2200 or re.search(BLOCK,q):return None
    frames=(
        rf"(.+?)[.;:]\s*(?:in (?:this|the) (?:case|situation|example|scenario),? )?{WH}(?: {KIND})? (?:does|do|did|would) (?:this|the [a-z-]+|the (?:above|preceding) (?:case|example|situation|scenario|description)) (?:most clearly |most directly |best )?(?:illustrate|demonstrate|exemplify|represent|exhibit|describe|use|apply)",
        rf"(.+?)[.;:]\s*(?:what|which(?: of the following)?)(?: {KIND})? (?:would|should) (?:this|the (?:above|preceding) (?:case|situation|example|scenario)) (?:be called|be classified as|be identified as|be described as)",
        rf"(.+?)[.;:]\s*(?:this is|this represents) (?:an? )?(?:example|instance|illustration) of {WH}(?: {KIND})?",
        rf"(.+?)[.;:]\s*(?:in (?:this|the) (?:case|situation|scenario),? )?{WH}(?: {KIND})? (?:is|was|would be) (?:most clearly |most directly )?(?:being demonstrated|illustrated|exemplified|applied|utilized|represented)",
    )
    for f in frames:
        m=re.fullmatch(f,q)
        if m:
            text=span(m[1])
            if text is None:return None
            p=diagnostic(text,choices)
            if p:return p[0],"r31_subject_bounded_vignette",p[2],p[3]
    return None
