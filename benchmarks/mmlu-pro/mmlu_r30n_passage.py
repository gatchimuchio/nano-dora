# SPDX-License-Identifier: Apache-2.0
"""Source-bound explicit roles, causation, purpose and replacement."""
import re
from mmlu_model_support import clean
from mmlu_r30n_relation import R,V,ROLES,VERBS,KIND,WH
from mmlu_r30n_kb import term
from mmlu_semantic_features import equivalent
BAD=r"\b(?:if|unless|perhaps|possibly|allegedly|reportedly|might|could have|would have|according to|claims that|speculated|hypothetical)\b"
def eq(a,b):return term(a)==term(b) or equivalent(term(a),term(b))
def fact(s):
    if re.search(BAD,s):return None
    m=re.fullmatch(rf"(?:the )?({R}) of (.+?) (?:is|are|was|were) (not )?(.+)",s)
    if m:return term(m[2]),ROLES[m[1]],term(m[4]),not m[3]
    m=re.fullmatch(rf"(.+?) ({V}) (.+)",s)
    if m and not re.search(r"\b(?:no|not|never|except)\b",m[3]):return term(m[1]),VERBS[m[2]],term(m[3]),True
    m=re.fullmatch(r"(.+?) (?:occurred|happened|resulted) because (?:of )?(.+)",s)
    if m:return term(m[1]),"cause",term(m[2]),True
    m=re.fullmatch(r"(.+?) was (?:done|created|introduced|adopted) (?:in order )?to (.+)",s)
    if m:return term(m[1]),"function",term(m[2]),True
    m=re.fullmatch(r"(.+?) (?:is|was) (?:replaced|superseded) by (.+)",s)
    if m:return term(m[1]),"replacement",term(m[2]),True
    return None
def infer(q,choices):
    q=clean(q)
    if len(q)>4500:return None
    m=re.fullmatch(r"(?:passage|text|excerpt|source|given passage|read the following(?: passage)?):\s*(.+?)[.;]\s*(?:according to (?:the )?(?:passage|text|excerpt|source)[,:]?\s*|based (?:only )?on (?:the )?(?:passage|text|excerpt|source)[,:]?\s*)(.+)",q)
    if not m:return None
    facts=[fact(s) for s in re.split(r"\s*[.;]\s*",m[1])]
    if not facts or None in facts or len(facts)>35:return None
    def supported(a,r,b,sign=True):
        votes={p for x,e,y,p in facts if eq(a,x) and r==e and eq(b,y)}
        return votes=={sign}
    target=m[2]
    m=re.fullmatch(rf"{WH}(?: {KIND})? (?:is|are|was|were) (?:the )?({R}) of (.+)",target)
    if m:
        r=ROLES[m[1]];a=m[2];hits=[i for i,c in enumerate(choices) if supported(a,r,c)]
    else:
        m=re.fullmatch(rf"{WH}(?: {KIND})? ({V}) (.+)",target)
        if m:
            r=VERBS[m[1]];hits=[i for i,c in enumerate(choices) if supported(c,r,m[2])]
        elif m:=re.fullmatch(r"why did (.+?) (?:occur|happen|take place)",target):
            hits=[i for i,c in enumerate(choices) if supported(m[1],"cause",c)]
        elif m:=re.fullmatch(r"what replaced (.+)",target):
            hits=[i for i,c in enumerate(choices) if supported(m[1],"replacement",c)]
        elif re.fullmatch(rf"{WH}(?: (?:statement|claim|assertion))? (?:is|are) (?:explicitly )?(?:supported|stated|affirmed|true|correct)",target):
            hits=[i for i,c in enumerate(choices) if (f:=fact(clean(c))) and supported(*f)]
        else:return None
    if len(hits)==1:
        i=hits[0];return i,"r30_passage_typed_entailment",f"stated source propositions: {facts}",term(choices[i])
    return None
