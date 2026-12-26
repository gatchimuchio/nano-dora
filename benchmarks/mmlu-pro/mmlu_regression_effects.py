# SPDX-License-Identifier: Apache-2.0
"""Explicit comparative-change, treatment interaction, standardized effects."""
import math
import re
from fractions import Fraction as F
from mmlu_model_support import clean,number,result,NUM

def _fields(raw):
    fields={}
    for seg in re.split(r"[;,]\s*",raw):
        m=re.fullmatch(rf"\s*([a-z][a-z -]{{0,48}})\s*(?:=|:|is|was)\s*({NUM})\s*(%)?\s*",seg)
        if not m or m[1] in fields:raise ValueError("invalid field")
        fields[m[1].strip()]=(number(m[2]),m[3])
    return fields

def _vals(fields,names,rate=False):
    vals=[fields[n] for n in names]
    if rate:return [v/(100 if u else 1) for v,u in vals]
    if any(u for v,u in vals):raise ValueError("unexpected rate")
    return [v for v,u in vals]

def infer(question,choices):
    q=clean(question)
    try:
        m=re.fullmatch(r"(?:two-period study|before-after study|difference-in-differences study|comparative intervention study)\s*:\s*(.+)[.;]\s*(.+)",q)
        if m:
            d=_fields(m[1]);n=("treated before","treated after","control before","control after")
            if set(d)!=set(n):return None
            u={x[1] for x in d.values()}
            if len(u)!=1:return None
            a,b,c,e=_vals(d,n,rate="%" in u);t=m[2]
            if not re.fullmatch(r"(?:estimate|calculate|compute|what is) (?:the )?(?:difference[- ]in[- ]differences(?: estimator| estimate| effect)?|difference in changes|change difference)",t):return None
            return result("comparative_change_did","subtract control-group change from treated-group change; retain before/after and group assignments",(b-a)-(e-c),choices,"rate" if "%" in u else "number",approximate=True)
        m=re.fullmatch(r"(?:linear interaction model|interaction regression|moderation model)\s*:\s*(.+)[.;]\s*(.+)",q)
        if m:
            fields=_fields(m[1]);names=("intercept","x coefficient","z coefficient","interaction coefficient")
            if set(fields)!=set(names):return None
            a,b,c,d=_vals(fields,names);t=m[2]
            p=re.fullmatch(rf"(?:predict y|(?:what is|calculate) (?:the )?predicted y) (?:at|when) x\s*=\s*({NUM}) (?:and|,) z\s*=\s*({NUM})",t)
            if p:
                x,z=map(number,p.groups());v=a+b*x+c*z+d*x*z;trace="evaluate y=b0+bx*x+bz*z+bix*x*z"
            else:
                p=re.fullmatch(rf"(?:calculate|what is) (?:the )?(?:marginal effect|slope) of ([xz]) (?:at|when) ([xz])\s*=\s*({NUM})",t)
                if not p or p[1]==p[2]:return None
                v=(b if p[1]=="x" else c)+d*number(p[3]);trace="differentiate interaction model holding moderator fixed"
            return result("regression_interaction",trace,v,choices,approximate=True)
        m=re.fullmatch(r"(?:two independent samples|independent groups|group summary)\s*:\s*(.+)[.;]\s*(.+)",q)
        if m:
            fields=_fields(m[1]);names=("group a mean","group a sd","group a n","group b mean","group b sd","group b n")
            if set(fields)!=set(names):return None
            a,s,n,b,t,k=_vals(fields,names)
            if min(s,t)<0 or min(n,k)<2 or n.denominator!=1 or k.denominator!=1:return None
            target=m[2]
            if re.fullmatch(r"(?:calculate|find|what is) (?:the )?(?:pooled standard deviation|cohen's d(?: for a (?:minus|versus) b)?|hedges' g(?: for a (?:minus|versus) b)?)",target):
                if "pooled standard deviation" not in target and "for a " not in target:return None
                df=n+k-2;sp=math.sqrt(float(((n-1)*s*s+(k-1)*t*t)/df))
                if sp==0:return None
                if "pooled" in target:v=sp
                else:
                    v=float(a-b)/sp
                    if "hedges" in target:return None # exact/approximate correction convention needs specification
                return result("standardized_pooled_difference","pool independent sample variances by degrees of freedom; preserve requested contrast direction",v,choices,approximate=True)
            if re.fullmatch(r"(?:calculate|find|what is) (?:the )?standard error of the difference (?:in means|of means)",target):
                v=math.sqrt(float(s*s/n+t*t/k))
                return result("independent_mean_difference_se","variance of the independent mean difference is s_a²/n_a+s_b²/n_b",v,choices,approximate=True)
        m=re.fullmatch(r"(?:multiple regression|linear regression results)\s*:\s*(.+)[.;]\s*(.+)",q)
        if m:
            fields=_fields(m[1]);names=("sample size","predictor count","r squared")
            if set(fields)!=set(names):return None
            n,k,r=_vals(fields,names,rate=True)
            if n.denominator!=1 or k.denominator!=1 or not 0<=r<=1 or not 0<k<n-1:return None
            if any(fields[x][1] for x in names[:2]):return None
            t=m[2]
            if re.fullmatch(r"(?:calculate|what is|find) (?:the )?adjusted r squared",t):
                return result("regression_adjusted_r2","adjust R² by residual and total degrees of freedom",1-(1-r)*(n-1)/(n-k-1),choices,"rate",approximate=True)
            if re.fullmatch(r"(?:calculate|what is|find) (?:the )?(?:overall )?f statistic",t) and r<1:
                return result("regression_overall_f","divide explained variance per predictor by residual variance per residual degree of freedom",(r/k)/((1-r)/(n-k-1)),choices,approximate=True)
    except (ValueError,KeyError,ZeroDivisionError,OverflowError):return None
