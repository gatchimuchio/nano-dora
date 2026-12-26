# SPDX-License-Identifier: Apache-2.0
"""Mixed reversible enzyme inhibition model using explicitly given alpha factors."""
from mmlu_r31q_support import *
def mixed(vmax,km,s,a,b):
    positive(vmax,km);nonnegative(s)
    if min(a,b)<1:raise ValueError("inhibition factors")
    return vmax*s/(a*km+b*s),vmax/b,km*a/b
MODELS=(Model(r"mixed reversible michaelis menten enzyme inhibition with specified alpha and alpha prime factors",{
"vmax":scalar("uninhibited maximum rate"),"km":scalar("uninhibited michaelis constant"),"s":scalar("substrate concentration in same units as michaelis constant"),"a":scalar("alpha factor multiplying michaelis term"),"b":scalar("alpha prime factor multiplying substrate term")},{
q:out("mixed_enzyme_"+str(i),"v=Vmax[S]/(alpha Km+alpha-prime[S]); apparent parameters from denominator rescaling.",lambda i=i,**k:mixed(**k)[i]) for i,q in enumerate(("inhibited initial reaction rate","apparent maximum rate","apparent michaelis constant"))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
