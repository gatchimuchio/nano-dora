# SPDX-License-Identifier: Apache-2.0
"""Fixed-effect synthesis and DerSimonian-Laird random-effects estimators."""
from mmlu_r30q_support import *

def meta(y,s,kind):
    if len(y)!=len(s) or not 2<=len(y)<=100 or min(s)<=0:raise ValueError("positive study standard errors")
    w=[1/(x*x) for x in s]
    W=sum(w);mu=sum(x*z for x,z in zip(y,w))/W
    Q=sum(z*(x-mu)**2 for x,z in zip(y,w));df=len(y)-1
    if kind=="fixed":return mu
    if kind=="std":return math.sqrt(float(1/W))
    if kind=="Q":return Q
    if kind=="I2":return max(F(0),(Q-df)/Q) if Q>0 else F(0)
    C=W-sum(z*z for z in w)/W
    positive(C)
    tau=max(F(0),(Q-df)/C)
    if kind=="tau":return tau
    w2=[1/(x*x+tau) for x in s]
    return sum(x*z for x,z in zip(y,w2))/sum(w2)

def mh(tab):
    if len(tab)<2 or any(len(row)!=4 or any(x<0 or x.denominator!=1 for x in row) or sum(row)<=0 for row in tab):raise ValueError("valid stratified 2x2 counts")
    a=sum(a*d/(a+b+c+d) for a,b,c,d in tab)
    b=sum(b*c/(a+b+c+d) for a,b,c,d in tab)
    positive(b)
    return a/b

MODELS=(
 Model(r"independent study meta-analysis using inverse-variance weighting",{"y":vec("study effect estimates"),"s":vec("study standard errors")},{
 r"fixed-effect pooled estimate":out("meta_fixed_effect","normalized inverse-variance weighted effect estimate",lambda **v:meta(**v,kind="fixed"),approx=True),
 r"fixed-effect pooled standard error":out("meta_fixed_se","square root of inverse total inverse-variance weight",lambda **v:meta(**v,kind="std"),approx=True),
 r"cochran's q|cochran q statistic":out("meta_cochran_q","weighted residual sum of squares about fixed pooled effect",lambda **v:meta(**v,kind="Q"),approx=True),
 r"i-squared|i\^2":out("meta_i_squared","max(0,(Q-(k-1))/Q), with Q=0 giving zero",lambda **v:meta(**v,kind="I2"),kind="rate",approx=True),
 r"dersimonian-laird between-study variance":out("meta_dl_tau","nonnegative method-of-moments between-study variance estimator",lambda **v:meta(**v,kind="tau"),approx=True),
 r"dersimonian-laird random-effects pooled estimate":out("meta_dl_random_effect","reweight studies by reciprocal variance plus estimated between-study variance",lambda **v:meta(**v,kind="random"),approx=True)}),
 Model(r"mantel-haenszel stratified odds ratio with each row ordered as a,b,c,d",{"tab":mat("stratum counts")},{
 r"mantel-haenszel common odds ratio":out("mantel_haenszel_or","sum over strata a*d/n divided by sum b*c/n",mh,approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
