# SPDX-License-Identifier: Apache-2.0
"""Exact sample autocorrelation and stationary AR(1) moments; Holt recursion."""
from mmlu_r31q_support import *
def acf(x,k,mode):
    n=len(x);k=integer(k,0,n-1);m=sum(x)/n
    a=sum((x[i]-m)*(x[i-k]-m) for i in range(k,n))
    if mode=="cov":return a/n
    d=sum((v-m)**2 for v in x);positive(d)
    return a/d
def ar1(c,p,v,k,mode):
    if abs(p)>=1:raise ValueError("stationarity")
    nonnegative(v);k=integer(k,0,200)
    mean=c/(1-p);var=v/(1-p*p)
    if mode=="mean":return mean
    if mode=="variance":return var
    if mode=="cov":return var*p**k
    return p**k
def holt(x,l,b,a,g,h,mode):
    probability(a,g);h=integer(h,1,100)
    for y in x:
        new=a*y+(1-a)*(l+b);b=g*(new-l)+(1-g)*b;l=new
    return l+h*b if mode=="forecast" else (l,b)
MODELS=(
 Model(r"observed time series with sample-mean centering and denominator n",{"x":vec("observations|observed series"),"k":scalar("lag")},{
 r"sample autocovariance at lag":out("sample_autocovariance","sum products of mean-centered offset pairs divided by full sample size",lambda **v:acf(**v,mode="cov")),
 r"sample autocorrelation at lag":out("sample_autocorrelation","divide lag-k centered product sum by lag-zero sum",lambda **v:acf(**v,mode="acf"))}),
 Model(r"covariance-stationary ar\(1\) process with zero-mean white noise",{"c":scalar("constant term|intercept"),"p":scalar("autoregressive coefficient"),"v":scalar("innovation variance"),"k":scalar("lag")},{
 r"unconditional mean":out("ar1_mean","c/(1-phi)",lambda **v:ar1(**v,mode="mean")),
 r"unconditional variance":out("ar1_variance","innovation variance/(1-phi^2)",lambda **v:ar1(**v,mode="variance")),
 r"autocovariance at lag":out("ar1_autocovariance","stationary variance multiplied by phi^lag",lambda **v:ar1(**v,mode="cov")),
 r"autocorrelation at lag":out("ar1_autocorrelation","phi^lag under stationary AR(1)",lambda **v:ar1(**v,mode="acf"))}),
 Model(r"holt linear trend smoothing with additive trend and initial level and trend before observations",{"x":vec("observations"),"l":scalar("initial level"),"b":scalar("initial trend"),"a":rate("level smoothing parameter"),"g":rate("trend smoothing parameter"),"h":scalar("forecast horizon")},{
 r"final level and trend vector":out("holt_state","apply Holt additive level and trend recursions in sample order",lambda **v:holt(**v,mode="state"),"vector"),
 r"forecast at specified horizon":out("holt_forecast","final level plus horizon times final trend",lambda **v:holt(**v,mode="forecast"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
