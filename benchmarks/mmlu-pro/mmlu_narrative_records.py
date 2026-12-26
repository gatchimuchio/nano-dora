# SPDX-License-Identifier: Apache-2.0
"""Compile fully consumed single-subject prose observations into typed records.

This is a grammar projection, not an answer pattern. Every original numeric
observation and unit must be accounted for, and a second subject is rejected.
"""
from dataclasses import dataclass
import re
from mmlu_model_support import clean, NUM, number

_SUBJ=r"(?:firm|company|business|corporation|organization|bank|retailer|manufacturer|project|economy|hospital|study|trial|survey|test|sample|population|model|market|investment|portfolio|bond|security)"
_VERB=r"(?:has|had|reports?|reported|records?|recorded|observes?|observed|shows?|showed|earns?|earned|incurs?|incurred|contains?|contained|provides?|provided)"
_LINK=r"(?:=|:|is|are|was|were|equals?|equal(?:s|led)? to|amount(?:s|ed) to|total(?:s|ed)?|of|at|comes? to|came to|stands? at|stood at)"
_ASK=r"(?:calculate|compute|determine|find|give|what (?:is|are|was|were|will be|would be)|how much is|how many are)\s+"
_SPLIT=re.compile(r"\s*;\s*|(?<!\d)[.]\s+|(?<=\d)[.]\s+(?=[a-z])|,\s+|\s+(?:and|while)\s+")
_SCALE={'thousand':1000,'million':10**6,'billion':10**9}
@dataclass(frozen=True)
class Record:
    fields: tuple
    target: str
    subject: str
    def canonical(self):
        return "; ".join(f"{k.replace('_',' ')}={v}" for k,v in self.fields)+". Find "+self.target

def project(question, fields):
    if not isinstance(question,str) or not 15<=len(question)<=2400:return None
    q=clean(question)
    # Final ask must be separate. No hypotheticals, tradeoffs, negated or
    # counterfactual values are converted into unconditional observations.
    if re.search(r"\b(?:if|unless|except|either|instead|rather than|not|never|approximately|about|more than|less than|at least|at most|assuming|would have|could have)\b",q):return None
    m=re.fullmatch(rf"(.+?)(?:[.;:]\s+|,\s+(?:and\s+)?)({_ASK})(.+)",q)
    if not m:return None
    data,target=m[1],m[3].strip()
    target=re.sub(r"^(?:the |its |this )","",target)
    target=re.sub(rf"^(?:{_SUBJ})'s ","",target)
    target=re.sub(rf" (?:for|of) (?:the|this) {_SUBJ}$","",target)
    if not re.fullmatch(r"[a-z][a-z0-9 /'()%-]{1,100}",target):return None
    subject=""
    m=re.match(rf"^(?:a|an|the|this) ({_SUBJ}) (?:{_VERB}|with)\s+",data)
    if not m:m=re.match(rf"^({_SUBJ})\s+(?:{_VERB})\s+",data)
    if m:
        subject=m[1];data=data[m.end():]
    else:
        data=re.sub(r"^(?:given|data|observations?|inputs?|financial data|trial data|economic data)\s*[:=]?\s*","",data)
    aliases={}
    for key,(names,kind) in fields.items():
        for alias in (key.replace("_"," "),*names):
            alias=clean(alias)
            if alias in aliases and aliases[alias]!=(key,kind):return None
            aliases[alias]=(key,kind)
    label="|".join(map(re.escape,sorted(aliases,key=len,reverse=True)))
    value=rf"(?P<currency>\$|usd\s+)?\s*(?P<num>{NUM})(?:\s+(?P<scale>thousand|million|billion))?\s*(?P<unit>%|dollars|usd|shares|units|people|persons|patients|respondents|observations|person-years|years)?"
    forward=re.compile(rf"^(?P<label>{label})\s*(?:{_LINK}\s*|\s+){value}$")
    reverse=re.compile(rf"^{value}\s+(?:in|of|for)\s+(?P<label>{label})$")
    found={}
    clauses=_SPLIT.split(data)
    if not 1<=len(clauses)<=22:return None
    for part in clauses:
        part=part.strip()
        # A repeated subject prefix must be identical, not merely a second firm.
        sm=re.match(rf"^(?:the|this) ({_SUBJ})(?:'s\s+|\s+(?:{_VERB})\s+)",part)
        if sm:
            if subject and subject!=sm[1]:return None
            subject=subject or sm[1];part=part[sm.end():]
        if part.startswith("its "):
            if not subject:return None
            part=part[4:]
        part=re.sub(r"^(?:a|an|the)\s+","",part)
        match=forward.fullmatch(part) or reverse.fullmatch(part)
        if not match:return None
        d=match.groupdict();key,kind=aliases[d["label"]]
        if key in found:return None
        try:
            v=number(d["num"])*_SCALE.get(d["scale"],1)
        except ValueError:return None
        u=d["unit"];c=d["currency"]
        if abs(v)>10**18:return None
        if (c or u in ("dollars","usd")) and kind!="cash":return None
        if u=="%":
            if kind!="rate" or d["scale"]:return None
            v/=100
        elif u in ("shares","units","people","persons","patients","respondents","observations","person-years","years") and kind not in ("number","count"):return None
        if kind=="count" and v.denominator!=1:return None
        found[key]=v
    if not found:return None
    return Record(tuple(sorted(found.items())),target,subject)
