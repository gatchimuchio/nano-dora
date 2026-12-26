# SPDX-License-Identifier: Apache-2.0
"""Educational survival analysis using explicitly supplied risk-set tables."""
from mmlu_r31q_support import *
def verify(r,d):
    matching(r,d);r=[integer(x,1) for x in r];d=[integer(x,0,y) for x,y in zip(d,r)]
    if any(r[j+1]>r[j]-d[j] for j in range(len(r)-1)):raise ValueError("inconsistent closed risk-set course")
    return r,d
def survival(r,d,mode):
    r,d=verify(r,d);s=math.prod(F(n-x,n) for n,x in zip(r,d))
    if mode=="KM":return s
    if mode=="NA":return sum(F(x,n) for n,x in zip(r,d))
    if mode=="event":return 1-s
    if not s:raise ValueError("Greenwood formula undefined after end riskset")
    return s*s*sum(F(x,n*(n-x)) for n,x in zip(r,d))
def median(t,r,d):
    r,d=verify(r,d);matching(t,r)
    if min(t)<0 or any(x>=y for x,y in zip(t,t[1:])):raise ValueError("ordered event times")
    s=F(1)
    for x,n,e in zip(t,r,d):
        s*=F(n-e,n)
        if s<=F(1,2):return x
    raise ValueError("median not reached")
MODELS=(
 Model(r"closed cohort survival event table without delayed entry|kaplan-meier risk-set table for a closed cohort",{"r":vec("risk set sizes|at risk counts"),"d":vec("event counts|failure counts")},{
 r"kaplan-meier cumulative survival probability":out("km_survival","product of conditional survival factors (n-d)/n",lambda **v:survival(**v,mode="KM"),"rate"),
 r"kaplan-meier cumulative event probability":out("km_failure","one minus product of conditional survival probabilities",lambda **v:survival(**v,mode="event"),"rate"),
 r"nelson-aalen cumulative hazard":out("nelson_aalen","sum event counts divided by risk-set sizes",lambda **v:survival(**v,mode="NA")),
 r"greenwood estimated survival variance":out("greenwood_var","square of Kaplan-Meier survival multiplied by Greenwood sum",lambda **v:survival(**v,mode="greenwood"))}),
 Model(r"kaplan-meier dated event table for a closed cohort",{"t":vec("event times"),"r":vec("risk set sizes"),"d":vec("event counts")},{
 r"estimated median survival time":out("km_median","first event time where product-limit survival falls to at most one half",median)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
