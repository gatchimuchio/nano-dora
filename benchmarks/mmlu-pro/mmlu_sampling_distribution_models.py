# SPDX-License-Identifier: Apache-2.0
"""Finite-population and count distribution probability laws."""
from fractions import Fraction as F
from math import comb,factorial,exp
import re
from mmlu_extended_model_support import *
P=rf"({NUM})\s*(%)?"
def rate(a,b):return number(a)/(100 if b else 1)
def hyper(n,k,s,x):return F(comb(k,x)*comb(n-k,s-x),comb(n,s)) if 0<=x<=k and 0<=s-x<=n-k else F(0)
def rising(v,n):
    r=F(1)
    for i in range(n):r*=v+i
    return r
def infer(question,choices):
    q=clean(question)
    try:
        natural=re.fullmatch(r"(?:an? )?(?:lot|population|urn|batch|container|box) (?:has|contains|of) (\d{1,4}) (?:items|objects|balls|units), (?:of which |with )?(\d{1,4}) (?:are )?(defective|marked|red|successes)\. (?:a (?:simple )?random sample of )?(\d{1,4})(?: items| objects| balls| units)? (?:are |is )?(?:drawn|selected|sampled) without replacement[.;]\s*(?:find|calculate|what is) (?:the )?probability of (exactly|at least|at most) (\d{1,4}) (defective|marked|red|successes)(?: items?| balls?| objects?| units?)?",q)
        formal=re.fullmatch(r"hypergeometric model:\s*population\s*=\s*(\d{1,4})\s*;\s*successes\s*=\s*(\d{1,4})\s*;\s*draws\s*=\s*(\d{1,4})\s*[.;]\s*(?:find|calculate|what is) (?:the )?probability of (exactly|at least|at most) (\d{1,4}) successes",q)
        if natural or formal:
            if natural:
                n,k,s,x=map(int,(natural[1],natural[2],natural[4],natural[6]));op=natural[5]
                if natural[3]!=natural[7]:return None
            else:n,k,s,x=map(int,(formal[1],formal[2],formal[3],formal[5]));op=formal[4]
            if not 0<=k<=n<=1000 or not 0<=s<=n or not 0<=x<=s or n<=0:return None
            xx=[x] if op=="exactly" else range(x,s+1) if op=="at least" else range(x+1)
            return result("sampling_hypergeometric","sum choose(success,x) choose(failure,s-x) / choose(population,sample)",sum((hyper(n,k,s,i) for i in xx),F(0)),choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"(?:multivariate hypergeometric model|sampling without replacement)\s*:\s*category counts\s*=\s*({V})\s*;\s*sample category counts\s*=\s*({V})\s*[.;]\s*{ASK}(?:joint )?probability",q):
            n=tuple(bounded_int(v,0,1000) for v in seq(m[1]));k=tuple(bounded_int(v,0,1000) for v in seq(m[2]))
            if len(n)!=len(k) or sum(n)>2000 or not sum(n) or sum(k)>sum(n):return None
            r=1
            for a,b in zip(n,k):r*=comb(a,b)
            return result("sampling_multivariate_hypergeom","product of within-category combinations over total combinations",F(r,comb(sum(n),sum(k))),choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"(?:independent bernoulli trials|negative binomial model)\s*:\s*(?:success probability|p)\s*=\s*{P}\s*[.;]\s*{ASK}probability that success number (\d{{1,3}}) occurs on trial (\d{{1,3}})",q):
            p=rate(m[1],m[2]);r,n=map(int,m.groups()[2:])
            if not 0<=p<=1 or not 1<=r<=n<=500:return None
            return result("sampling_negative_binomial","choose positions of r-1 prior successes; last trial succeeds",comb(n-1,r-1)*p**r*(1-p)**(n-r),choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"beta-binomial model:\s*alpha\s*=\s*({NUM})\s*;\s*beta\s*=\s*({NUM})\s*;\s*trials\s*=\s*(\d{{1,3}})\s*[.;]\s*{ASK}probability of exactly (\d{{1,3}}) successes",q):
            a,b=map(number,m.groups()[:2]);n,k=map(int,m.groups()[2:])
            if not a>0 or not b>0 or not 0<=k<=n<=300:return None
            return result("sampling_beta_binomial","integrate binomial likelihood against beta prior using rising factorials",comb(n,k)*rising(a,k)*rising(b,n-k)/rising(a+b,n),choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"poisson thinning model:\s*mean count\s*=\s*({NUM})\s*;\s*independent retention probability\s*=\s*{P}\s*[.;]\s*{ASK}(retained count mean|retained count variance|probability of exactly (\d{{1,3}}) retained events)",q):
            l=number(m[1]);p=rate(m[2],m[3]);mean=l*p
            if not 0<=l<=500 or not 0<=p<=1:return None
            if m[5]:
                k=bounded_int(m[5],0,150)
                v=exp(-float(mean))*float(mean**k/factorial(k))
                return result("sampling_poisson_thinning","independent Bernoulli marking gives Poisson mean lambda*p",v,choices,"rate",approximate=True)
            return result("sampling_poisson_thinning","independent Bernoulli marking gives Poisson mean lambda*p",mean,choices)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):return None
