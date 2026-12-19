# SPDX-License-Identifier: Apache-2.0
"""First-order depletion and ratio comparison from half-life and elapsed time."""
import re
from math import log2, isfinite
from mmlu_atoms import _clean, _N
from mmlu_solution import _rounded

_T=r"(?:s|sec(?:onds?)?|min(?:utes?)?|h|hr|hrs|hours?|days?|years?)"
_FRACTIONS={"half":.5,"quarter":.25,"third":1/3,"two thirds":2/3,"one-third":1/3,"one-quarter":.25,"one half":.5,"one-sixteenth":1/16,"one eighth":1/8,"one-eighth":1/8,"one-fourth":.25,"one-tenth":.1}

def _time(s):
    if s.startswith("year"):return 365.25*86400
    if s.startswith("day"):return 86400
    if s.startswith("h"):return 3600
    if s.startswith("min"):return 60
    return 1

def _pick(c,tag,trace,v,unit,scale=lambda m:1):
    if not isfinite(v) or v<=0:return None
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(rf"({_N}){unit}",s)
        if m and _rounded(m[1],v,scale(m)):hits.append(i)
    if len(hits)==1:return hits[0],"decay_"+tag,trace,format(v,".12g")

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(x) for x in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,KeyError):return None

def _infer(q,c):
    n=_N;t=_T
    if m:=re.fullmatch(rf"a certain radioactive material has a half-life of ({n}) ({t})\. starting with ({n}) grams? of this material, how many grams will be left after ({n}) ({t})",q):
        h=float(m[1])*_time(m[2]);mass=float(m[3]);elapsed=float(m[4])*_time(m[5])
        return _pick(c,"mass","first-order N(t)=N0*2^(-t/half-life)",mass*2**(-elapsed/h),r" (?:g|grams?)")
    if m:=re.fullmatch(rf"a radioactive isotope, which is used in diagnostic imaging, has a half-life of ({n}) ({t})\. if a quantity of this isotope has an activity of ({n}) mci when it is delivered to a hospital, how much activity will remain ({n}) ({t}) after delivery\? \(mci=([a-z]+)\)",q):
        h=float(m[1])*_time(m[2]);a=float(m[3]);elapsed=float(m[4])*_time(m[5])
        # Only same-unit ratios; no clinical dose recommendation or interpretation of the unit label.
        return _pick(c,"activity","activity scales with number of undecayed nuclei; same-unit ratio 2^(-t/half-life)",a*2**(-elapsed/h),r" mci")
    if m:=re.fullmatch(rf"({n})picogram\(pg\) of (\^\d+[a-z]+) decays by (?:\(\^0 _-1\)|\^0_-1)\\beta emission to ({n}) pg in ({n}) ({t})\. find the half-life of \2",q):
        initial,final,elapsed=float(m[1]),float(m[3]),float(m[4])*_time(m[5])
        if initial>final>0:
            return _pick(c,"half_from_ratio","half-life=t/log2(initial/final)",elapsed/log2(initial/final),rf" ({t})",lambda m:_time(m[2]))
    if m:=re.fullmatch(rf"([a-z]+-\d+) has a half-life of ({n}) ({t})\. find the time period during which a given amount of this material is reduced by ({'|'.join(_FRACTIONS)})",q):
        h=float(m[2])*_time(m[3]);remaining=1-_FRACTIONS[m[4]]
        return _pick(c,"reduced_by","remaining fraction=1-reduced fraction; t=-half-life*log2(remaining)",-h*log2(remaining),rf" ({t})",lambda m:_time(m[2]))
    if m:=re.fullmatch(rf"if the half-life of a radioactive substance is ({n}) ({t}), how long will it take, in ({t}), for ({'|'.join(_FRACTIONS)}) of the substance to decay",q):
        h=float(m[1])*_time(m[2]);remaining=1-_FRACTIONS[m[4]]
        return _pick(c,"elapsed","t=-half-life*log2(1-decayed fraction)",-h*log2(remaining)/_time(m[3]),r"")
    if m:=re.fullmatch(rf"the half-life of ([a-z]+) is ({n}) ({t})\. after how many ({t}) will only ({'|'.join(_FRACTIONS)}) of a \1 sample remain",q):
        h=float(m[2])*_time(m[3]);v=-h*log2(_FRACTIONS[m[5]])
        return _pick(c,"remaining_fraction","t=-half-life*log2(remaining fraction)",v,rf" ({t})",lambda m:_time(m[2]))
    if m:=re.fullmatch(rf"a sample of a radioactive material contains (one million|{n}) radioactive nuclei\. the half-life is ({n}) ({t})\. how many nuclei remain after ({n}) ({t})",q):
        a=1e6 if m[1]=="one million" else float(m[1]);h=float(m[2])*_time(m[3]);elapsed=float(m[4])*_time(m[5])
        return _pick(c,"nuclei","expected surviving nuclei=N0*2^(-t/half-life)",a*2**(-elapsed/h),r" nuclei")
    if m:=re.fullmatch(rf"a radioactive sample contains two different isotopes, ([a-z]) and ([a-z])\. \1 has a half-life of ({n}) ({t}), and \2 has a half-life of ({n}) ({t})\. initially in the sample there are (twice|three times|four times) as many atoms of \1 as of \2\. in how many ({t}) will the ratio of the number of atoms of \1 to \2 be reversed",q):
        if m[1]==m[2]:return None
        a=float(m[3])*_time(m[4]);b=float(m[5])*_time(m[6]);ratio={"twice":2,"three times":3,"four times":4}[m[7]]
        if a<b:
            return _pick(c,"ratio_reverse","N_A/N_B=R*2^(-t*(1/hA-1/hB)); solve for 1/R",2*log2(ratio)/(1/a-1/b)/_time(m[8]),r"")
    if m:=re.fullmatch(rf"what is the half-life of an unstable substance if ({n})% of any given amount of the substance decomposes in (one|{n}) ({t})",q):
        pct=float(m[1]);elapsed=(1 if m[2]=="one" else float(m[2]))*_time(m[3])
        if 0<pct<100:
            v=-elapsed/log2(1-pct/100);hits=[]
            for i,s in enumerate(c):
                k=re.fullmatch(rf"(\d+)/(\d+) ({t})",s)
                if k and abs(float(k[1])/float(k[2])*_time(k[3])-v)<1e-8:hits.append(i)
                elif k:=re.fullmatch(rf"({_N}) ({t})",s):
                    if abs(float(k[1])*_time(k[2])-v)<1e-8:hits.append(i)
                elif k:=re.fullmatch(rf"(\d+) and (\d+)/(\d+) ({t})",s):
                    if abs((float(k[1])+float(k[2])/float(k[3]))*_time(k[4])-v)<1e-8:hits.append(i)
            if len(hits)==1:return hits[0],"decay_percent","half-life=-elapsed/log2(1-decomposed fraction)",format(v,".12g")
    if m:=re.fullmatch(rf"a radioactive sample has a half-life of ({n}) ({t})\. if we start with ({n}) grams? of it at noon, how much remains at (\d{{1,2}}):(\d{{2}}) pm",q):
        hour,minute=int(m[4]),int(m[5])
        if 1<=hour<=12 and 0<=minute<60:
            elapsed=((hour%12)*60+minute)*60;h=float(m[1])*_time(m[2])
            return _pick(c,"clock_mass","elapsed since noon; N=N0*2^(-elapsed/half-life)",float(m[3])*2**(-elapsed/h),r" (?:g|grams?)")
    if m:=re.fullmatch(r"an ancient (?:egyptian )?(mummy|body) is found\. a count of the radiation\s*emitted from the c\^14 in the body is only (one eighth|one-quarter|one-sixteenth|half) that\s*found in persons who have died recently\. about how old is\s*the \1\? \(the half-life of c\^14 is ("+n+r") years\.\)",q):
        f=_FRACTIONS[m[2]]
        return _pick(c,"carbon_dating","assuming unchanged background and matching initial carbon ratio, t=-half-life*log2(fraction)",-float(m[3])*log2(f),r" years old")
