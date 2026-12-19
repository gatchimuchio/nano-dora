# SPDX-License-Identifier: Apache-2.0
"""Evaluate explicit field completeness separately from the content's truth.

Only a closed list of requested field names can be evaluated. Missing,
blank, duplicate and filled fields are distinct; unknown content is not
evidence of a completed field.
"""
import re
from .records import _norm

_NAME=r"[a-z][a-z0-9 -]{0,50}"
_REVISION=re.compile(r"\b(?:revised|superseded|corrected|withdrawn|retracted|voided|disregard|ignore|invalidated)\b")
_UNKNOWN=re.compile(r"^(?:[-_?]{1,}|n/?a|tbd|pending|unknown|not recorded|not available|not applicable|blank|missing|none)$")
_NEG=re.compile(r"\b(?:not|no|never|without|except|rather than|instead|only|unless|either)\b")

def _names(s):
    parts=re.split(r", and | and |, ",s)
    if len(parts)<2 or len(parts)>8:return None
    parts=tuple(p.removeprefix("the ").removesuffix(" field") for p in parts)
    if len(set(parts))!=len(parts) or any(not re.fullmatch(_NAME,p) or _NEG.search(p) for p in parts):
        return None
    return parts

def resolve(q,labels,descriptions,body,kind):
    if kind!="score" or len(q)>700 or len(body)>100000:return None
    q=_norm(q).rstrip("?.:")
    if _REVISION.search(body.lower()) or _NEG.search(q):return None
    m=re.fullmatch(r"(?:rate|assess|evaluate) (?:the )?(?:completeness|documentation) of (?:the )?(?:following )?(?:fields|items|details)(?: in (?:the )?(?:document|record|form|report))?: (.+)",q)
    if not m:
        m=re.fullmatch(r"how completely does (?:the |this )?(?:document|record|form|report) (?:record|document|include|list|specify) (.+)",q)
    if not m:return None
    fields=_names(m[1])
    if fields is None:return None
    found={}
    for n,line in enumerate(body.splitlines(),1):
        k,sep,v=_norm(line).partition(":")
        if not sep or k not in fields:continue
        if k in found:return None
        v=v.strip()
        known=bool(v and not _UNKNOWN.fullmatch(v))
        if known and (len(v)>120 or _NEG.search(v) or re.search(r"\b(?:maybe|possibly|unconfirmed|unclear|unknown|pending|tbd)\b",v)):
            return None
        found[k]=(n,known)
    # Field absence is not a blank field unless the record's closed scope has
    # been established. Every requested field must be present as a label.
    if set(found)!=set(fields):return None
    complete=sum(v for _,v in found.values())
    parsed=[]
    for d in descriptions:
        d=_norm(d).rstrip(".")
        # Require the level to describe exactly the requested field group,
        # with no additional quality or validation requirement.
        if m:=re.fullmatch(r"(all|some|none) (?:of )?(?:the )?(?:requested|required|listed) fields (?:are|is) (?:completed|filled|populated|documented)",d):
            parsed.append(m[1])
        elif re.fullmatch(r"(?:no|none of the) (?:requested|required|listed) fields (?:are|is) (?:completed|filled|populated|documented)",d):
            parsed.append("none")
        elif re.fullmatch(r"(?:all|each of the) (?:requested|required|listed) fields (?:are|is) (?:completed|filled|populated|documented)",d):
            parsed.append("all")
        else:return None
    if sorted(parsed)!=["all","none","some"]:return None
    state="none" if complete==0 else "all" if complete==len(fields) else "some"
    return parsed.index(state),"completeness.closed_fields",(f"fields={fields}",f"filled={complete}/{len(fields)}",f"lines={tuple(sorted(found.values()))}")
