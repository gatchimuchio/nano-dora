# SPDX-License-Identifier: Apache-2.0
"""Apply explicitly supplied hypothetical decision rules, exceptions, and priorities.

A missing observation is unknown, never false. Numeric comparisons preserve
units, strict versus inclusive endpoints, and the exact field identity.
"""
import re
from mmlu_model_support import NUM,clean,number
FIELD=r"[a-z][a-z0-9 -]{0,47}"
LABEL=r"[a-z][a-z0-9 -]{0,47}"
UNITS={"":"scalar","$":"usd","usd":"usd","dollars":"usd","%":"percent","year":"year","years":"year","month":"month","months":"month","day":"day","days":"day","hour":"hour","hours":"hour","points":"points","point":"points","people":"people","person":"people"}
def _value(s):
    m=re.fullmatch(rf"(\$)?\s*({NUM})\s*(usd|dollars|%|years?|months?|days?|hours?|points?|people|person)?",s.strip())
    if m:
        if m[1] and m[3] not in (None,"usd","dollars"):raise ValueError("conflicting unit")
        return UNITS[m[1] or m[3] or ""],number(m[2])
    if re.fullmatch(LABEL,s) and not re.search(r"\b(?:and|or|not|if|unless|except)\b",s):return "text",s
    raise ValueError("invalid literal")
def _fields(s):
    fields={}
    for part in re.split(r"\s*[.;]\s*|,\s+(?=[a-z])",s):
        m=re.fullmatch(rf"({FIELD}?)\s*(?:=|:|\bis\b|\bequals\b|\bwas\b)\s*(.+)",part.strip())
        if not m or m[1].strip() in fields:raise ValueError("bad observation")
        fields[m[1].strip()]=_value(m[2])
    return fields
OPS={
 "at least":lambda a,b:a>=b, "no less than":lambda a,b:a>=b,
 "at most":lambda a,b:a<=b,"no more than":lambda a,b:a<=b,
 "greater than":lambda a,b:a>b,"more than":lambda a,b:a>b,"above":lambda a,b:a>b,
 "less than":lambda a,b:a<b,"below":lambda a,b:a<b,"under":lambda a,b:a<b,
 "exactly":lambda a,b:a==b,"equal to":lambda a,b:a==b,
 "not equal to":lambda a,b:a!=b,"not":lambda a,b:a!=b,
 "":lambda a,b:a==b,
}
def _condition(s,depth=0):
    if depth>8:raise ValueError("too deeply nested")
    s=s.strip()
    if s.startswith("not (") and s.endswith(")"):return ("not",_condition(s[5:-1],depth+1))
    if s.startswith("(") and s.endswith(")"):return _condition(s[1:-1],depth+1)
    if " and " in s and " or " in s:raise ValueError("ambiguous mixed coordination")
    for sep,op,prefix in ((" and ","and","both "),(" or ","or","either ")):
        if sep in s:
            return (op,tuple(_condition(x,depth+1) for x in s.removeprefix(prefix).split(sep)))
    op="|".join(sorted(filter(None,OPS),key=len,reverse=True))
    m=re.fullmatch(rf"({FIELD}?)\s+(?:is|are|was|equals)\s+(?:(?:({op}))\s+)?(.+)",s)
    if not m:raise ValueError("invalid condition")
    field,rel,val=m[1].strip(),m[2] or "",_value(m[3])
    if val[0]=="text" and rel not in ("","not","equal to","not equal to","exactly"):raise ValueError("ordinal text")
    return "atom",field,rel,val
def _eval(t,d):
    if t[0]=="atom":
        _,f,rel,val=t
        if f not in d or d[f][0]!=val[0]:return None
        return OPS[rel](d[f][1],val[1])
    if t[0]=="not":
        v=_eval(t[1],d);return not v if v is not None else None
    values=[_eval(x,d) for x in t[1]]
    if t[0]=="and":return False if False in values else True if None not in values else None
    return True if True in values else False if None not in values else None

def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:hypothetical policy|policy rules|decision rules|eligibility rules)\s*:\s*(.+)[.;]\s*(?:applicant facts|case facts|record|application facts|observations)\s*:\s*(.+)[.;]\s*(which (?:decision|classification|category|outcome) (?:applies|follows)|what is (?:the )?(?:decision|classification|outcome|category)|is (?:the applicant|the application|the claim|the case) eligible)",q)
        if not m:return None
        rules,record,target=m.groups();data=_fields(record);rule_parts=re.split(r"\s*[.;]\s*",rules)
        answer=None
        if rule_parts[0].startswith("apply the first matching rule:"):
            rule_parts[0]=rule_parts[0].split(":",1)[1].strip()
            default=False
            for i,r in enumerate(rule_parts):
                if r.startswith("otherwise "):
                    if i!=len(rule_parts)-1:raise ValueError("default not last")
                    c=re.fullmatch(rf"otherwise (?:classify as|assign|return|decide) ({LABEL})",r)
                    if not c:raise ValueError("unknown default")
                    if answer is None:answer=c[1]
                    default=True;continue
                c=re.fullmatch(rf"if (.+?)(?:, then | then |, )(?:classify as|assign|return|decide) ({LABEL})",r)
                if not c:raise ValueError("unknown decision rule")
                cond=_condition(c[1])
                if answer is None:
                    hit=_eval(cond,data)
                    if hit is None:return None
                    if hit:answer=c[2]
            if not default:return None
        else:
            if not target.startswith("is "):return None
            # No sufficiency is invented from a mere 'requires' clause.
            match=re.fullmatch(r"(?:the applicant|the application|the claim|the case) is eligible if and only if (.+)",rule_parts[0])
            if not match:return None
            eligible=_eval(_condition(match[1]),data)
            exceptions=[]
            for p in rule_parts[1:]:
                ex=re.fullmatch(r"(?:the applicant|the application|the claim|the case) is (?:ineligible|excluded|not eligible) if (.+)",p)
                if not ex:raise ValueError("unsupported exception")
                exceptions.append(_eval(_condition(ex[1]),data))
            if eligible is False or True in exceptions:answer="no"
            elif eligible is True and None not in exceptions:answer="yes"
            else:return None
        if answer is None:return None
        if target.startswith("is ") and answer not in ("yes","no"):return None
        hits=[i for i,c in enumerate(choices) if clean(c)==answer]
        return (hits[0],"policy_rule_application","evaluate supplied field predicates with inclusive/strict endpoints, explicit rule priority and exception semantics",answer) if len(hits)==1 else None
    except (ValueError,OverflowError,TypeError):return None
