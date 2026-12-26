# SPDX-License-Identifier: Apache-2.0
"""Natural equalities among named quantities, solved over exact rationals."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,number,NUM,result
_NAME=r"[a-z][a-z0-9-]{0,24}"
_ITEM=r"[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}"
_NUM=rf"(?:{NUM}|once|twice|thrice|one|two|three|four|five|six|seven|eight|nine|ten|half)"
_WORDS={"once":1,"twice":2,"thrice":3,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"half":F(1,2)}
def n(s):return F(_WORDS[s]) if s in _WORDS else number(s)
def _parse(raw):
    # Each clause must be consumed and preserve its quantity type.
    raw=re.sub(r" (?:in total|altogether|together)$","",raw)
    m=re.fullmatch(rf"({_NAME}) has ({_NUM}) (more|fewer|less) ({_ITEM}) than ({_NAME})",raw)
    if m:
        a,v,sign,item,b=m.groups()
        if a==b or n(v)<0:return None
        return {a:F(1),b:F(-1)},n(v)*(1 if sign=="more" else -1),item
    m=re.fullmatch(rf"({_NAME}) has ({_NUM}) ({_ITEM}) (more|fewer|less) than ({_NAME})",raw)
    if m:
        a,v,item,sign,b=m.groups()
        if a==b or n(v)<0:return None
        return {a:F(1),b:F(-1)},n(v)*(1 if sign=="more" else -1),item
    m=re.fullmatch(rf"({_NAME}) has ({_NUM})(?: times)? as many ({_ITEM}) as ({_NAME})",raw)
    if m:
        a,v,item,b=m.groups()
        if a==b or n(v)<=0:return None
        return {a:F(1),b:-n(v)},F(0),item
    m=re.fullmatch(rf"({_NAME}) has ({_NUM}) ({_ITEM})",raw)
    if m:
        a,v,item=m.groups();return {a:F(1)},n(v),item
    m=re.fullmatch(rf"(?:together,? )?({_NAME}(?:,\s*{_NAME})*(?:,? and {_NAME})) have (?:a total of )?({_NUM}) ({_ITEM})(?: in total| altogether| together)?",raw)
    if m:
        names=tuple(re.split(r",\s*(?:and )?| and ",m[1]))
        if len(names)<2 or len(set(names))!=len(names):return None
        return dict.fromkeys(names,F(1)),n(m[2]),m[3]
    m=re.fullmatch(rf"the (?:total|sum) (?:number|quantity) of ({_ITEM}) (?:held|owned|contained) by ({_NAME}(?:,\s*{_NAME})*(?:,? and {_NAME})) (?:is|was) ({_NUM})",raw)
    if m:
        names=tuple(re.split(r",\s*(?:and )?| and ",m[2]))
        if len(set(names))!=len(names):return None
        return dict.fromkeys(names,F(1)),n(m[3]),m[1]
    return None
def _solve(rows,names):
    a=[[r.get(k,F(0)) for k in names]+[b] for r,b,_ in rows];piv=[];j=0
    for c in range(len(names)):
        at=next((i for i in range(j,len(a)) if a[i][c]),None)
        if at is None:continue
        a[j],a[at]=a[at],a[j];d=a[j][c];a[j]=[v/d for v in a[j]]
        for i,row in enumerate(a):
            if i!=j and row[c]:
                d=row[c];a[i]=[v-d*w for v,w in zip(row,a[j])]
        piv.append(c);j+=1
    if any(not any(r[:-1]) and r[-1] for r in a) or len(piv)!=len(names):return None
    out={names[p]:a[i][-1] for i,p in enumerate(piv)}
    if any(v<0 or v.denominator!=1 for v in out.values()):return None
    if any(sum(out[k]*v for k,v in r.items())!=b for r,b,_ in rows):return None
    return out
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(rf"(.+?)[.;]\s*how many ({_ITEM}) does ({_NAME}) have",q)
        if not m:return None
        raw,item,target=m.groups()
        parts=re.split(r"\s*[.;]\s*",raw)
        rows=tuple(_parse(x) for x in parts)
        if not 2<=len(rows)<=12 or None in rows or any(r[2]!=item for r in rows):return None
        names=sorted({k for r,_,_ in rows for k in r})
        if not 2<=len(names)<=8 or target not in names:return None
        v=_solve(rows,names)
        if v is None:return None
        return result("linear_story_counts","exact simultaneous relations for "+item+": "+str(v),v[target],choices,units=(item,))
    except (ValueError,ArithmeticError,TypeError):return None
