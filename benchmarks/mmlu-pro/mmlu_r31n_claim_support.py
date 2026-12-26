# SPDX-License-Identifier: Apache-2.0
"""Three-valued evaluation of bounded named-subject typed claims."""
import re
from mmlu_model_support import clean
from mmlu_r31n_kb import kb
from mmlu_r31n_role_queries import R,V,ROLES,VERBS
from mmlu_r30n_assertion import claim as old_claim,BASE
from mmlu_r30n_temporal import date_text
B="|".join(map(re.escape,sorted(BASE,key=len,reverse=True)))
PRON=r"(?:it|they|this (?:process|concept|structure|mechanism|entity|system|organ|term|institution|theory|method|event|work))"
def atom(s,topic=None,g=None):
    g=g or kb();s=clean(s).strip(" :")
    def sub(t):
        return topic if topic and re.fullmatch(PRON,t) else g.known(t)
    m=re.fullmatch(rf"(?:the )?({R}) of (.+?) (?:is|are|was|were) (not )?(.+)",s)
    if m:n,r,v,p=sub(m[2]),ROLES[m[1]],m[4],not m[3]
    elif (m:=re.fullmatch(rf"(.+?) (?:has|had) (?:a |an |the )?({R}) of (.+)",s)):
        n,r,v,p=sub(m[1]),ROLES[m[2]],m[3],True
    elif (m:=re.fullmatch(rf"(.+?) (?:does|do) not ({B}) (.+)",s)):
        n,r,v,p=sub(m[1]),BASE[m[2]],m[3],False
    elif (m:=re.fullmatch(rf"(.+?) ({V}) (.+)",s)):
        n,r,v,p=sub(m[1]),VERBS[m[2]],m[3],True
    elif (m:=re.fullmatch(r"(.+?) (?:was|is) (?:published|signed|adopted|established|founded|created) in (.+)",s)):
        n,r,v,p=sub(m[1]),"year",m[2],True
    else:return old_claim(g,s,topic)
    if n is None or (topic and n!=topic):return None
    if g.role_holds(n,r,v):return p,f"{n} --{r}--> {v}"+(" explicitly negated" if not p else "")
    if r in ("year","start_year","end_year"):
        a,b=g.date(n,r),date_text(v)
        if a is not None and b is not None and a!=b:return not p,f"point date {n} --{r}--> {a}, not {b}"
    return None
def evaluate(s,topic=None,g=None):
    g=g or kb();s=clean(s)
    if r:=atom(s,topic,g):return r
    # Conjoin or disjoin only complete claims. A compound value like
    # 'transport and storage' is first attempted as a whole typed assertion.
    for sep in (" and "," or "):
        parts=s.split(sep)
        if len(parts)<2:continue
        if len(parts)>5:return None
        rs=[atom(x,topic,g) for x in parts]
        if not all(rs):return None
        valid=all(r[0] for r in rs) if sep==" and " else any(r[0] for r in rs)
        return valid,repr(rs)
    return None
