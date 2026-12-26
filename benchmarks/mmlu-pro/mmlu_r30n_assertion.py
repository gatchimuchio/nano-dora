# SPDX-License-Identifier: Apache-2.0
"""Complete typed claims; unknown facts never imply falsehood."""
import re
from mmlu_model_support import clean
from mmlu_r30n_kb import kb
from mmlu_r30n_relation import R,V,ROLES,VERBS,WH
BASE={"produce":"product","generate":"product","secrete":"product","use":"input","consume":"input","require":"input","occur in":"location","take place in":"location","contain":"component","consist of":"component","cause":"effect","lead to":"effect","target":"target","bind to":"receptor","originate from":"origin"}
B="|".join(map(re.escape,sorted(BASE,key=len,reverse=True)))
REF=r"(?:it|this (?:process|concept|structure|mechanism|entity|system|organ|term|institution|theory|method))"
def claim(g,s,topic=None):
    s=clean(s).strip(" :")
    def subject(raw):return topic if topic and re.fullmatch(REF,raw) else g.known(raw)
    m=re.fullmatch(rf"(?:the )?({R}) of (.+?) (?:is|are|was|were) (not )?(.+)",s)
    if m:n,r,o,p=subject(m[2]),ROLES[m[1]],m[4],not m[3]
    else:
        m=re.fullmatch(rf"(.+?) (?:does|do) not ({B}) (.+)",s)
        if m:n,r,o,p=subject(m[1]),BASE[m[2]],m[3],False
        else:
            m=re.fullmatch(rf"(.+?) ({V}) (.+)",s)
            if m:n,r,o,p=subject(m[1]),VERBS[m[2]],m[3],True
            else:
                m=re.fullmatch(r"(.+?) (?:is|are|was|were) (not )?(?:a |an |the )?(?:(?:type|kind|member|instance|example|form) of )?(.+)",s)
                if not m:return None
                n,o,p=subject(m[1]),m[3],not m[2]
                if n and (not topic or topic==n) and (g.equal(n,o) or g.path(n,o) or g.describe(o,n)):
                    return p,f"{n} taxonomy/definition {o}" + (" explicitly negated" if not p else "")
                return None
    if n is None or (topic and topic!=n):return None
    if g.holds(n,r,o):return p,f"{n} --{r}--> {o}"+(" explicitly negated" if not p else "")
    if r in ("year","start_year","end_year"):
        from mmlu_r30n_temporal import date_text
        a,b=g.date(n,r),date_text(o)
        if a is not None and b is not None and a!=b:return not p,f"{n} exact {r}={a}, not {b}"
    return None
def statement(g,s,topic):
    for join in (" and "," or "):
        if join in s:
            parts=s.split(join)
            if not 2<=len(parts)<=4:return None
            rows=[claim(g,a,topic) for a in parts]
            if join==" and ":
                if any(r and not r[0] for r in rows):return False,repr(rows)
                if all(r and r[0] for r in rows):return True,repr(rows)
            else:
                if any(r and r[0] for r in rows):return True,repr(rows)
                if all(r and not r[0] for r in rows):return False,repr(rows)
            break
    return claim(g,s,topic)
def infer(q,choices):
    q=clean(q);g=kb();topic=None
    m=re.fullmatch(rf"{WH}(?: (?:statement|assertion|claim|description|proposition))? (?:is|are) (?:factually )?(true|false|correct|incorrect|not true|not correct)(?: (?:about|regarding|concerning) (.+))?",q)
    if not m:
        m=re.fullmatch(r"all of the following (?:statements|claims|assertions) (?:about|regarding) (.+?) are (?:true|correct) except(?: for)?",q)
        if not m:return None
        topic=g.known(m[1]);want=False
        if not topic:return None
    else:
        want=m[1] in ("true","correct")
        if m[2]:
            topic=g.known(m[2])
            if not topic:return None
    rows=[statement(g,clean(c),topic) for c in choices]
    hits=[i for i,r in enumerate(rows) if r is not None and r[0]==want]
    if len(hits)==1:
        i=hits[0];return i,"r30_typed_claim_truth",rows[i][1],str(want).lower()
    return None
