# SPDX-License-Identifier: Apache-2.0
"""Jackknife bias and standard error, with explicit leave-one-out estimates."""
from mmlu_r31q_support import *
def jack(full,loo):
    n=len(loo)
    if n<2:raise ValueError("at least two leave-one-out estimates")
    ave=sum(loo)/n;bias=(n-1)*(ave-full)
    var=F(n-1,n)*sum((x-ave)**2 for x in loo)
    return bias,full-bias,var,sqrt(var),[n*full-(n-1)*x for x in loo]
def percentile(boot,p):
    if len(boot)<2:raise ValueError("replicate count")
    probability(p);xs=sorted(boot);h=p*(len(xs)-1);i=h.numerator//h.denominator
    return xs[i] if i==len(xs)-1 else xs[i]+(h-i)*(xs[i+1]-xs[i])
MODELS=(
Model(r"delete one jackknife resampling with one estimate for each omitted observation",{"full":scalar("full sample estimate"),"loo":vec("leave one out estimates in observation order")},{
q:out("jackknife_"+str(i),"Compute mean leave-one-out estimate, jackknife pseudo-values, bias and variance.",lambda i=i,**k:jack(**k)[i],kind,approx=i==3) for i,(q,kind) in enumerate((("estimated bias","number"),("bias corrected estimate","number"),("jackknife variance estimate","number"),("jackknife standard error","number"),("jackknife pseudo value vector","vector")))}),
Model(r"bootstrap replicate empirical quantile by linear interpolation at zero based rank p times n minus one",{"boot":vec("bootstrap replicate estimates"),"p":rate("quantile probability")},{
r"interpolated bootstrap quantile":out("bootstrap_quantile_linear","Sort then linearly interpolate adjacent replicate ranks.",percentile)}))
def infer(question,choices):return infer_models(question,choices,MODELS)
