# SPDX-License-Identifier: Apache-2.0
"""Natural-language stratified event tables and pooled/standardized comparisons."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,result,number,NUM
NAME=r"[a-z][a-z0-9-]{0,29}"
COUNT=r"\d{1,9}"
EVENT=r"(?:experienced the event|had the outcome|were successful|experienced the outcome)"
def infer(question,choices):
    try:
        q=clean(question)
        m=re.fullmatch(r"(?:stratified study|stratified observations|in a stratified study|study results)\s*:\s*(.+)[.;]\s*((?:which|what|calculate|determine|find|is there) .+)",q)
        if not m:return None
        source,target=m.groups();rows={};groups=None;event=None;weights=None
        for part in re.split(r"[.;]\s*",source):
            row=re.fullmatch(rf"in (?:stratum|subgroup) ({NAME}), ({COUNT}) of ({COUNT}) in group ({NAME}) ({EVENT}) (?:and|while) ({COUNT}) of ({COUNT}) in group ({NAME}) ({EVENT})",part)
            if row:
                s,a,n,g,e,b,k,h,f=row.groups();a,n,b,k=map(int,(a,n,b,k))
                if s in rows or not 0<=a<=n or not 0<=b<=k or not n or not k or g==h or e!=f:return None
                if groups is None:groups=(g,h);event=e
                if set(groups)!={g,h} or e!=event:return None
                rows[s]={g:(a,n),h:(b,k)};continue
            w=re.fullmatch(r"common stratum weights\s*:\s*(.+)",part)
            if w and weights is None:
                weights={}
                for item in w[1].split(","):
                    x=re.fullmatch(rf"\s*({NAME})\s*=\s*({NUM})\s*(%)?\s*",item)
                    if not x or x[1] in weights:return None
                    weights[x[1]]=number(x[2])/(100 if x[3] else 1)
                if any(v<0 for v in weights.values()) or sum(weights.values())!=1:return None
                continue
            return None
        if not 2<=len(rows)<=40 or groups is None:return None
        if weights is not None and set(weights)!=set(rows):return None
        g,h=groups
        pooled={x:F(sum(row[x][0] for row in rows.values()),sum(row[x][1] for row in rows.values())) for x in groups}
        strata={s:{x:F(*z[x]) for x in groups} for s,z in rows.items()}
        diff=[r[g]-r[h] for r in strata.values()];agg=pooled[g]-pooled[h]
        reversal=all(d>0 for d in diff) and agg<0 or all(d<0 for d in diff) and agg>0
        rule="stratified_comparison";trace="bind successes and denominators by declared stratum and group; compute exact conditional and pooled ratios"
        t=re.sub(r"^(?:calculate|compute|find|determine|what is) (?:the )?","",target)
        if t in ("which group has the higher event rate overall","which group has the higher pooled event rate"):
            if not agg:return None
            answer=g if agg>0 else h
        elif t=="which group has the higher event rate in every stratum":
            if all(d>0 for d in diff):answer=g
            elif all(d<0 for d in diff):answer=h
            else:return None
        elif t in ("is there a reversal between every stratum and the pooled comparison","is there a simpson's paradox reversal","is there simpson's paradox"):
            answer="yes" if reversal else "no"
        elif t in ("which phenomenon is illustrated by the reversal","which paradox is illustrated"):
            if not reversal:return None
            answer="simpson's paradox"
        else:
            r=re.fullmatch(rf"(pooled event rate|standardized event rate) (?:of|for) group ({NAME})",t)
            if r and r[2] in groups:
                if r[1].startswith("standardized"):
                    if weights is None:return None
                    v=sum(weights[s]*strata[s][r[2]] for s in rows)
                    return result(rule+"_standardized",trace+"; standardized with explicit common weights",v,choices,"rate",approximate=True)
                return result(rule+"_pooled",trace,pooled[r[2]],choices,"rate",approximate=True)
            r=re.fullmatch(rf"(event rate|risk) (?:of|for) group ({NAME}) in stratum ({NAME})",t)
            if r and r[2] in groups and r[3] in rows:return result(rule+"_conditional",trace,strata[r[3]][r[2]],choices,"rate",approximate=True)
            r=re.fullmatch(rf"(pooled risk ratio|pooled risk difference|standardized risk difference|standardized risk ratio|mantel-haenszel odds ratio) (?:for|of) group ({NAME}) (?:versus|relative to) group ({NAME})",t)
            if not r or set(r.groups()[1:])!=set(groups):return None
            task,a,b=r.groups()
            if task.startswith("standardized"):
                if weights is None:return None
                ra=sum(weights[s]*strata[s][a] for s in rows);rb=sum(weights[s]*strata[s][b] for s in rows)
            else:ra,rb=pooled[a],pooled[b]
            if task=="mantel-haenszel odds ratio":
                numer=F(0);denom=F(0)
                for row in rows.values():
                    ca,na=row[a];cb,nb=row[b];numer+=F(ca*(nb-cb),na+nb);denom+=F((na-ca)*cb,na+nb)
                v=numer/denom
            else:v=ra/rb if task.endswith("ratio") else ra-rb
            return result(rule+"_contrast",trace,v,choices,"number" if task.endswith("ratio") else "rate",approximate=True)
        hits=[i for i,c in enumerate(choices) if clean(c).removeprefix("group ")==answer]
        return (hits[0],rule,trace,answer) if len(hits)==1 else None
    except (ValueError,ZeroDivisionError,OverflowError):return None
