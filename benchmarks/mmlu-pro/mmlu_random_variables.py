# SPDX-License-Identifier: Apache-2.0
"""Finite populations, probability distributions and elementary entropy."""
from fractions import Fraction as F
from math import comb, log2, prod
from itertools import combinations
import re
from mmlu_atoms import _clean
from mmlu_discrete import _number
from mmlu_solution import _rounded

_NUM=r"\d{1,5}"
_FRAC=r"(?:[+-]?\d{1,12}(?:/\d{1,12}|\.\d{1,12})?)"
_WORDS="zero one two three four five six seven eight nine ten eleven twelve".split()

def _pick(c,tag,reason,value,parse):
    hits=[]
    for i,s in enumerate(c):
        try:
            if parse(s)==value:hits.append(i)
        except (ValueError,ArithmeticError,TypeError):pass
    if len(hits)==1:return hits[0],"random_"+tag,reason,str(value)

def _numeric(c,tag,reason,v):
    return _pick(c,tag,reason,v,_number)

def _prob(s):
    # Accept one fraction, decimal or integer, never a partial expression.
    return F(s) if re.fullmatch(_FRAC,s) else None

def _words(s):
    return int(s) if s.isdigit() else _WORDS.index(s)

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(s) for s in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError,IndexError):return None

def _infer(q,c):
    if m:=re.fullmatch(rf"suppose ({_NUM}) different integers are randomly chosen from between ({_NUM}) and ({_NUM}), inclusive\. what is the probability that they each have a different tens digit",q):
        k,a,b=map(int,m.groups())
        if not 0<=a<=b<=99 or not 1<=k<=min(10,b-a+1):return None
        groups=[sum(x//10==g for x in range(a,b+1)) for g in range(10)]
        numerator=sum(prod(v) for v in combinations(groups,k));denominator=comb(b-a+1,k)
        return _numeric(c,"distinct_tens",f"tens group sizes={groups}; choose {k} distinct groups, multiply sizes, sum; denominator C({b-a+1},{k})",F(numerator,denominator))
    if m:=re.fullmatch(r"assuming that a (\d{1,3}):(\d{1,3}) sex ratio exists for humans, what is the probability that a newly married couple, who plan to have a family of (\w+) children, will have (\w+) daughters? and (\w+) sons?",q):
        a,b=map(int,m.groups()[:2]);n,d,s=map(_words,m.groups()[2:])
        if a==b>0 and n==d+s and 1<=n<=40:
            return _numeric(c,"equal_binomial",f"independent equal-probability births, C({n},{d}) / 2^{n}",F(comb(n,d),2**n))
    if m:=re.fullmatch(rf"a box contains ({_NUM}) red, ({_NUM}) white, and ({_NUM}) black balls\. what is the probability of your drawing at random one red ball\? one black ball",q):
        r,w,b=map(int,m.groups());n=r+w+b
        if n>0:
            def parse(s):
                a=re.fullmatch(rf"p\(r\)=({_FRAC}), p\(b\)=({_FRAC})",s)
                return tuple(map(F,a.groups())) if a else None
            return _pick(c,"color_marginals",f"single draw uniform among {n} balls; colors red={r}, black={b}",(F(r,n),F(b,n)),parse)
    if m:=re.fullmatch(rf"if (\w+) messages having probabilities (.+) can be accommodated in a single communication system, determine the entropy",q):
        n=_words(m[1]);parts=re.findall(rf"\(({_FRAC})\)",m[2])
        if len(parts)!=n or not 2<=n<=64 or re.sub(rf"\({_FRAC}\)", "",m[2]).replace(",","").replace("and","").strip():return None
        p=list(map(F,parts))
        if min(p)<0 or sum(p)!=1:return None
        v=-sum(float(x)*log2(float(x)) for x in p if x)
        def parse(s):
            a=re.fullmatch(r"(\d+(?:\.\d+)?) bits/message",s)
            return v if a and _rounded(a[1],v) else None
        return _pick(c,"message_entropy",f"normalized probabilities {p}; H=-sum p log2 p",v,parse)
    if m:=re.fullmatch(r"given the probability distribution of the random variable x in the table below, compute e\(x\) and\s*var\(x\)\. x_i pr\(x=x_i\) (.+)",q):
        pairs=re.findall(rf"({_FRAC}) \(({_FRAC})\)",m[1])
        if len(pairs)>64 or not pairs or re.sub(rf"{_FRAC} \({_FRAC}\)","",m[1]).strip():return None
        x,p=map(list,zip(*(tuple(map(F,pair)) for pair in pairs)))
        if len(set(x))!=len(x) or min(p)<0 or sum(p)!=1:return None
        mean=sum(a*b for a,b in zip(x,p));var=sum(b*(a-mean)**2 for a,b in zip(x,p))
        def parse(s):
            a=re.fullmatch(rf"e\(x\)=({_FRAC}), var\(x\)=({_FRAC})",s)
            return tuple(map(F,a.groups())) if a else None
        return _pick(c,"finite_moments",f"values={x}; probabilities={p}; E=sum xp; Var=sum p(x-E)^2",(mean,var),parse)
    if m:=re.fullmatch(rf"let ([a-z]) be the random variable denoting the result of the single toss of a fair coin\. if the toss is heads, \1=({_FRAC})\. if the toss results in tails, \1=({_FRAC})\. what is the probability distribution of \1",q):
        h,t=map(F,m.groups()[1:])
        if h==t:return None
        def parse(s):
            a=re.fullmatch(rf"f\(({_FRAC})\)=\(({_FRAC})\) and f\(({_FRAC})\)=\(({_FRAC})\)",s)
            if not a:return None
            x,p,y,q=map(F,a.groups())
            return tuple(sorted(((x,p),(y,q))))
        return _pick(c,"fair_coin",f"assign head={h}, tail={t}, each probability 1/2",tuple(sorted(((h,F(1,2)),(t,F(1,2))))),parse)
    if m:=re.fullmatch(rf"an ordinary deck of cards containing ({_NUM}) red cards and ({_NUM}) black cards is shuffled and dealt out one card at a time without replacement\. let x_i be the color of the ith card\. compute h\(x_1,x_2,\\ldots,x_\{{({_NUM})\}}\) in bits",q):
        r,b,n=map(int,m.groups())
        if n==r+b and 1<=n<=10000:
            v=log2(comb(n,r))
            return _pick(c,"deck_entropy",f"uniform color sequences C({n},{r}); entropy log2 of count",v,lambda s: v if re.fullmatch(r"\d+(?:\.\d+)?",s) and _rounded(s,v) else None)
    if m:=re.fullmatch(rf"suppose \{{x_n:n\\geq 1\}} be independent and exponentially distributed with parameter ({_FRAC})\. what is the probability p\(\\limsup _\{{n \\rightarrow infty\}} x_n/\\log\(n\)=({_FRAC})\)\? return a numeric value",q):
        rate,limit=map(F,m.groups())
        if rate<=0:return None
        value=int(limit==1/rate)
        return _numeric(c,"exponential_limsup",f"P(X_n>c log n)=n^(-{rate} c); Borel-Cantelli convergence for rate*c>1, independence and divergence for rate*c<1; limsup={1/rate} a.s.",value)
