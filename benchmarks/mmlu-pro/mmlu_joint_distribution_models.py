# SPDX-License-Identifier: Apache-2.0
"""Bivariate finite probability models and exact moment/conditioning computations."""
from fractions import Fraction as F
from math import sqrt
import re
from mmlu_extended_model_support import *

def infer(question,choices):
    q=clean(question)
    try:
        if m:=re.fullmatch(rf"joint probability mass(?: function)? model\s*:\s*x values\s*=\s*({V})\s*;\s*y values\s*=\s*({V})\s*;\s*probability matrix with x rows and y columns\s*=\s*({M})\s*[.;]\s*(?:{ASK})?(.+)",q):
            x,y,p=seq(m[1]),seq(m[2]),matrix(m[3]);t=m[4]
            if len(x)!=len(p) or len(y)!=len(p[0]) or len(set(x))!=len(x) or len(set(y))!=len(y) or any(v<0 for r in p for v in r) or sum(map(sum,p))!=1:return None
            px=tuple(map(sum,p));py=tuple(map(sum,zip(*p)));mx=sum(v*w for v,w in zip(x,px));my=sum(v*w for v,w in zip(y,py))
            vx=sum((v-mx)**2*w for v,w in zip(x,px));vy=sum((v-my)**2*w for v,w in zip(y,py))
            xy=sum(a*b*p[i][j] for i,a in enumerate(x) for j,b in enumerate(y));cov=xy-mx*my
            trace="marginalize the explicit joint probability table and apply the requested conditional or moment functional"
            if t in ("marginal distribution of x","marginal distribution of y"):return vector_result("joint_probability_marginals",trace,px if t.endswith("x") else py,choices)
            if t in ("expected value of x","expected value of y","variance of x","variance of y","expected value of x*y","covariance of x and y","variance of x+y","variance of x-y"):
                v={"expected value of x":mx,"expected value of y":my,"variance of x":vx,"variance of y":vy,"expected value of x*y":xy,"covariance of x and y":cov,"variance of x+y":vx+vy+2*cov,"variance of x-y":vx+vy-2*cov}[t]
                return result("joint_probability_moments",trace,v,choices)
            if t=="correlation of x and y":
                if vx<=0 or vy<=0:return None
                return result("joint_probability_correlation",trace,float(cov)/sqrt(float(vx*vy)),choices,approximate=True)
            if t=="are x and y independent":
                return yes_no("joint_probability_independence",trace,all(p[i][j]==px[i]*py[j] for i in range(len(x)) for j in range(len(y))),choices)
            if z:=re.fullmatch(rf"probability of (x|y)\s*=\s*({NUM})(?: given (x|y)\s*=\s*({NUM}))?",t):
                var,a,given,b=z.groups();a=number(a)
                if given is None:
                    values,prob=(x,px) if var=="x" else (y,py);v=prob[values.index(a)] if a in values else F(0)
                else:
                    b=number(b)
                    gv,gp=(x,px) if given=="x" else (y,py)
                    if b not in gv or gp[gv.index(b)]==0:return None
                    d=gp[gv.index(b)]
                    if given==var:v=F(a==b)
                    else:
                        xv,yv=(a,b) if var=="x" else (b,a)
                        v=(p[x.index(xv)][y.index(yv)]/d if xv in x and yv in y else F(0))
                return result("joint_probability_conditional",trace,v,choices,"rate",approximate=True)
            if z:=re.fullmatch(rf"expected value of (x|y) given (x|y)\s*=\s*({NUM})",t):
                var,given,b=z.groups();b=number(b);gv,gp=(x,px) if given=="x" else (y,py)
                if b not in gv or gp[gv.index(b)]==0:return None
                k=gv.index(b);d=gp[k]
                if var==given:v=b
                elif var=="x":v=sum(a*p[i][k] for i,a in enumerate(x))/d
                else:v=sum(a*p[k][j] for j,a in enumerate(y))/d
                return result("joint_probability_conditional_mean",trace,v,choices)
    except (ValueError,TypeError,ZeroDivisionError,IndexError,OverflowError):return None
