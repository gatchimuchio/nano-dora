# SPDX-License-Identifier: Apache-2.0
"""Inference statistics with explicit sample/design and quantity contracts."""
from fractions import Fraction as F
from math import sqrt, erfc
import re

from mmlu_model_support import ASK, NUM, SEQ, clean, field, field_vector, number, result, seq


def chi_square(obs, expected):
    if len(obs)!=len(expected) or len(obs)<2 or min(obs)<0 or min(expected)<=0:
        raise ValueError("invalid categories")
    if sum(obs)!=sum(expected):raise ValueError("different total")
    return sum((a-b)**2/b for a,b in zip(obs,expected))


def contingency_test(table):
    if len(table)<2 or any(len(row)!=len(table[0]) for row in table) or len(table[0])<2:
        raise ValueError("invalid contingency table")
    if any(x<0 for row in table for x in row):raise ValueError("negative count")
    totals=[sum(row) for row in table]
    cols=[sum(row[j] for row in table) for j in range(len(table[0]))]
    n=sum(totals)
    if min(totals+cols)<=0:raise ValueError("empty row or column")
    exp=tuple(tuple(a*b/n for b in cols) for a in totals)
    chi=chi_square(tuple(x for row in table for x in row),tuple(x for row in exp for x in row))
    return chi,(len(table)-1)*(len(cols)-1),exp


def two_sample_t(n1,n2,m1,m2,s1,s2,pooled):
    if min(n1,n2)<2 or n1.denominator!=1 or n2.denominator!=1 or min(s1,s2)<0:
        raise ValueError("invalid samples")
    if pooled:
        v=((n1-1)*s1*s1+(n2-1)*s2*s2)/(n1+n2-2)
        se2=v*(1/n1+1/n2)
        df=n1+n2-2
    else:
        a,b=s1*s1/n1,s2*s2/n2
        se2=a+b
        if not se2:raise ValueError("zero standard error")
        df=se2*se2/(a*a/(n1-1)+b*b/(n2-1))
    if not se2:raise ValueError("zero standard error")
    return float(m1-m2)/sqrt(se2),df,sqrt(se2)


def anova(groups):
    if len(groups)<2 or min(map(len,groups))<2:
        raise ValueError("invalid groups")
    n=sum(map(len,groups))
    grand=sum(sum(g) for g in groups)/n
    means=[sum(g)/len(g) for g in groups]
    between=sum(len(g)*(mu-grand)**2 for g,mu in zip(groups,means))
    within=sum(sum((x-mu)**2 for x in g) for g,mu in zip(groups,means))
    dfb,dfw=len(groups)-1,n-len(groups)
    return (between,within,dfb,dfw)


def infer(question, choices):
    q=clean(question)
    if re.search(r"\b(?:except|not|unless|yates|continuity correction|weighted counts)\b",q):return None
    approx=bool(re.search(r"\b(?:rounded|round|closest|approximately|nearest)\b",q))
    f=lambda names:field(q,names)
    try:
        if re.search(r"\b(?:chi[- ]square|chi squared|pearson)\b",q) and re.search(ASK+r"(?:pearson'?s? )?(?:chi[- ]square|chi squared)(?: test)?(?: statistic| value)?",q):
            if "expected" in q and "observed" in q:
                o=field_vector(q,"observed(?: frequencies| counts| values)?")
                e=field_vector(q,"expected(?: frequencies| counts| values)?")
                val=chi_square(o,e)
                return result("inferential_chi_gof",f"observed={o}; expected={e}; sum((O-E)^2/E)",val,choices,approximate=approx)
            if "contingency" in q:
                m=re.search(r"\b(?:contingency table|table)\s*(?:is|=|:)\s*\[\s*((?:\[[^\[\]]{1,500}\](?:\s*,\s*)?){2,20})\s*\]",q)
                if not m:return None
                t=tuple(seq(v) for v in re.findall(SEQ,m[1]))
                val,df,exp=contingency_test(t)
                return result("inferential_chi_independence",f"observed={t}; row*column/N expected={exp}; degrees={df}; sum((O-E)^2/E)",val,choices,approximate=approx)
        if "contingency table" in q and re.search(ASK+r"(?:number of )?degrees of freedom",q):
            m=re.search(r"\b(\d+)\s*(?:x|by|×)\s*(\d+)\b",q)
            if m:
                a,b=map(int,m.groups())
                if min(a,b)>=2:return result("inferential_chi_df",f"rows={a}; columns={b}; df=(r-1)(c-1)",(a-1)*(b-1),choices)
        if "anova" in q and re.search(r"\b(?:one[- ]way|single[- ]factor)\b",q):
            ask=re.search(ASK+r"(?:anova )?(f(?:[- ]statistic| value)?|(?:between|within)(?:[- ]groups?)? (?:sum of squares|degrees of freedom))\b",q)
            if ask:
                g=re.findall(rf"\b(?:group|sample|treatment)\s*[a-z0-9]+\s*(?:is|=|:)\s*({SEQ})",q)
                if g: ssb,ssw,dfb,dfw=anova(tuple(seq(v) for v in g))
                else:
                    ssb=f("between(?:[- ]groups?)? sum of squares|ssb")
                    ssw=f("within(?:[- ]groups?)? sum of squares|ssw")
                    k=f("number of groups|groups"); n=f("total sample size|total observations")
                    if min(ssb,ssw)<0 or not 2<=k<n or k.denominator!=1 or n.denominator!=1:return None
                    dfb,dfw=k-1,n-k
                s=ask[1]
                values={"between sum of squares":ssb,"within sum of squares":ssw,"between degrees of freedom":dfb,"within degrees of freedom":dfw}
                s=re.sub(r"[- ]groups?","",s)
                if s.startswith("f"):
                    if ssw<=0:return None
                    val=(ssb/dfb)/(ssw/dfw)
                elif s in values:val=values[s]
                else:return None
                return result("inferential_anova",f"SSB={ssb}; SSW={ssw}; dfB={dfb}; dfW={dfw}; quantity={s}",val,choices,approximate=approx)
        if re.search(r"\b(?:welch'?s?|pooled|equal variances)\b",q) and re.search(r"\b(?:two-sample|two sample|independent samples?)\b",q):
            ask=re.search(ASK+r"(?:two[- ]sample )?(t[- ]statistic|t value|degrees of freedom|standard error)",q)
            if ask:
                n1,n2=f("n_?1|sample 1 size"),f("n_?2|sample 2 size")
                m1,m2=f("mean_?1|sample 1 mean|xbar_?1"),f("mean_?2|sample 2 mean|xbar_?2")
                s1,s2=f("s_?1|sample 1 standard deviation"),f("s_?2|sample 2 standard deviation")
                pooled="welch" not in q
                t,df,se=two_sample_t(n1,n2,m1,m2,s1,s2,pooled)
                val=t if ask[1].startswith("t") else df if ask[1]=="degrees of freedom" else se
                return result("inferential_two_sample_t",f"n=({n1},{n2}); means=({m1},{m2}); SD=({s1},{s2}); pooled={pooled}; t={t}; df={df}; SE={se}",val,choices,approximate=True)
        if "z-test" in q and "two-sided" in q and re.search(ASK+r"p[- ]value",q):
            z=f("(?:observed |test )?z(?:[- ]statistic| score)?")
            val=erfc(abs(float(z))/sqrt(2))
            return result("inferential_z_pvalue",f"two-sided p=erfc(|{z}|/sqrt(2))",val,choices,"rate",approximate=True)
        if "cohen" in q and re.search(ASK+r"(?:pooled )?cohen'?s? d",q):
            m1,m2=f("mean_?1|sample 1 mean"),f("mean_?2|sample 2 mean")
            if "pooled standard deviation" in q:
                s=f("pooled standard deviation")
                if s<=0:return None
                val=(m1-m2)/s
                return result("inferential_cohen_d",f"standardized mean difference ({m1}-{m2})/{s}",val,choices,approximate=approx)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
