# SPDX-License-Identifier: Apache-2.0
"""Measurement reliability, model selection, probabilistic prediction and association."""
from fractions import Fraction as F
from math import exp,log,sqrt
import re
from mmlu_extended_model_support import *
from mmlu_record_model import parse,require,output

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"(?:scale reliability|cronbach alpha model)\s*:\s*item variances\s*=\s*({V})\s*;\s*total score variance\s*=\s*({NUM})\s*[.;]\s*{ASK}(?:cronbach'?s alpha|coefficient alpha)",q):
            v=seq(m[1]);k=len(v);total=number(m[2])
            if k<2 or min(v)<0 or total<=0 or float(total)>(sum(sqrt(float(x)) for x in v))**2+1e-10:return None
            return result("diagnostics_reliability_alpha","k/(k-1) times [1 - sum item variances / total-score variance]",F(k,k-1)*(1-sum(v)/total),choices,approximate=True)
        if m:=re.fullmatch(rf"logistic regression model\s*:\s*intercept\s*=\s*({NUM})\s*;\s*coefficients\s*=\s*({V})\s*;\s*predictors\s*=\s*({V})\s*[.;]\s*{ASK}(log odds|odds|predicted probability)",q):
            a=number(m[1]);b,x=seq(m[2]),seq(m[3])
            if len(b)!=len(x):return None
            z=a+sum(u*v for u,v in zip(b,x))
            if abs(z)>100:return None
            v=z if m[4]=="log odds" else exp(float(z)) if m[4]=="odds" else 1/(1+exp(-float(z)))
            return result("diagnostics_logistic","compute linear predictor and apply exponential/inverse logit",v,choices,"rate" if m[4].endswith("probability") else "number",approximate=m[4]!="log odds")
        if m:=re.fullmatch(rf"probabilistic binary classifier\s*:\s*predicted positive probabilities\s*=\s*({V})\s*;\s*observed outcomes\s*=\s*({V})\s*[.;]\s*{ASK}(brier score|mean negative log likelihood with natural logarithm)",q):
            p,y=seq(m[1]),seq(m[2])
            if len(p)!=len(y) or min(p)<0 or max(p)>1 or any(a not in (0,1) for a in y):return None
            if m[3]=="brier score":v=sum((a-b)**2 for a,b in zip(p,y))/len(p)
            else:
                u=[a if b else 1-a for a,b in zip(p,y)]
                if min(u)<=0:return None
                v=-sum(log(float(a)) for a in u)/len(u)
            return result("diagnostics_probability_loss","proper score over each predicted probability and corresponding observed outcome",v,choices,approximate=True)
        if m:=re.fullmatch(rf"(?:contingency table|association table)\s*:\s*observed counts\s*=\s*({M})\s*[.;]\s*{ASK}(cramer'?s v|pearson contingency coefficient|phi coefficient magnitude)",q):
            x=matrix(m[1]);r,c=len(x),len(x[0]);n=sum(map(sum,x));rs=list(map(sum,x));cs=list(map(sum,zip(*x)))
            if n<=0 or min(r,c)<2 or min(*rs,*cs)<=0 or any(v<0 or v.denominator!=1 for row in x for v in row):return None
            chi=sum((x[i][j]-rs[i]*cs[j]/n)**2/(rs[i]*cs[j]/n) for i in range(r) for j in range(c))
            if m[2].startswith("cramer"):v=sqrt(float(chi/(n*min(r-1,c-1))))
            elif m[2].startswith("pearson"):v=sqrt(float(chi/(chi+n)))
            elif r==c==2:v=sqrt(float(chi/n))
            else:return None
            return result("diagnostics_association","compute expected frequencies and Pearson chi-square; standardize association by table dimensions",v,choices,approximate=True)
        if m:=re.fullmatch(rf"likelihood model\s*:\s*maximized log likelihood\s*=\s*({NUM})\s*;\s*parameter count\s*=\s*(\d{{1,6}})\s*;\s*sample size\s*=\s*(\d{{1,9}})\s*[.;]\s*{ASK}(aic|bic|corrected aic|aicc)",q):
            l=number(m[1]);k,n=map(int,m.groups()[1:3]);t=m[4]
            if not 0<k<n:return None
            v=2*k-2*l
            if t=="bic":v=k*log(n)-2*l
            elif t in ("corrected aic","aicc"):
                if n<=k+1:return None
                v+=F(2*k*(k+1),n-k-1)
            return result("diagnostics_model_selection","apply explicit log-likelihood penalized by number of fitted parameters",v,choices,approximate=True)
    except (ValueError,TypeError,ZeroDivisionError,OverflowError,IndexError):return None
