# SPDX-License-Identifier: Apache-2.0
"""Finite mortality/coverage models: conditional survival and present values."""
from fractions import Fraction as F
import re
from mmlu_model_support import clean,number,NUM,result
from mmlu_extended_model_support import ASK,V,seq,bounded_int
from mmlu_record_model import parse,require

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"life table model:\s*survivors at consecutive ages\s*=\s*({V})\s*;\s*first age\s*=\s*(\d{{1,3}})\s*[.;]\s*{ASK}(?:conditional )?probability (of survival from age|of death before age) (\d{{1,3}}) (?:to age|given alive at age) (\d{{1,3}})",q):
            s=seq(m[1]);a=int(m[2]);b,c=int(m[4]),int(m[5])
            if len(s)>121 or min(s)<0 or any(x.denominator!=1 for x in s) or any(v>u for u,v in zip(s,s[1:])) or not a<=min(b,c)<max(b,c)<a+len(s):return None
            start,end=(b,c) if "survival" in m[3] else (c,b)
            if start>=end or s[start-a]<=0:return None
            p=s[end-a]/s[start-a]
            if "death" in m[3]:p=1-p
            return result("actuarial_survival","conditional probability is remaining survivors / starting population",p,choices,"rate",approximate=True)
        if m:=re.fullmatch(rf"finite life insurance model:\s*annual conditional death probabilities\s*=\s*({V})\s*;\s*annual effective interest rate\s*=\s*({NUM})\s*(%)?\s*;\s*death benefit\s*=\s*\$?({NUM})\s*[.;]\s*{ASK}(expected present value of end-of-year death benefit|probability of at least one death over the horizon|expected present value of 1 annual survival annuity due)",q):
            qx=seq(m[1]);r=number(m[2])/(100 if m[3] else 1);b=number(m[4]);t=m[5]
            if len(qx)>120 or min(qx)<0 or max(qx)>1 or not -1<r<=10 or b<0:return None
            s=F(1);epv=F(0);ann=F(0)
            for y,p in enumerate(qx,1):
                ann+=s/(1+r)**(y-1)
                epv+=s*p*b/(1+r)**y
                s*=1-p
            v=epv if t.startswith("expected present value of end") else (1-s if t.startswith("probability") else ann)
            if t.startswith("expected present value of 1") and b!=1:return None
            return result("actuarial_finite_mortality","multiply conditional death by prior survival; discount each timed contingent payment",v,choices,"rate" if t.startswith("probability") else "cash",approximate=True)
        if m:=re.fullmatch(rf"insurance loss model:\s*loss amounts\s*=\s*({V})\s*;\s*probabilities\s*=\s*({V})\s*;\s*deductible\s*=\s*\$?({NUM})\s*;\s*policy payment limit\s*=\s*\$?({NUM})\s*[.;]\s*{ASK}(expected insurer payment|expected retained loss)",q):
            losses,ps=seq(m[1]),seq(m[2]);d,lim=number(m[3]),number(m[4])
            if len(losses)!=len(ps) or sum(ps)!=1 or min(ps)<0 or min(losses)<0 or min(d,lim)<0:return None
            p=sum(min(lim,max(0,x-d))*w for x,w in zip(losses,ps))
            if m[5].endswith("retained loss"):p=sum(x*w for x,w in zip(losses,ps))-p
            return result("actuarial_coverage","expected value of explicitly capped payment max(loss-deductible,0)",p,choices,"cash",approximate=True)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError):return None
