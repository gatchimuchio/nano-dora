# SPDX-License-Identifier: Apache-2.0
"""Finite nearest-neighbor random walk and runs of independent Bernoulli trials."""
from mmlu_r31q_support import *
def walk(n,i,p,which):
    n=integer(n,2,300);i=integer(i,0,n);positive(p,1-p)
    if which=="probability":
        if p==F(1,2):return F(i,n)
        z=(1-p)/p;return (1-z**i)/(1-z**n)
    if p==F(1,2):return i*(n-i)
    h=walk(n,i,p,"probability")
    return (n*h-i)/(2*p-1)
def wait_run(k,p):
    k=integer(k,1,100);positive(p);probability(p)
    if p==1:return k
    return (1-p**k)/((1-p)*p**k)
def run_prob(k,n,p):
    k=integer(k,1,100);n=integer(n,0,300);probability(p)
    if n<k:return F(0)
    a=[F(1)]+[F(0)]*(k-1)
    for _ in range(n):a=[sum(a)*(1-p)]+[x*p for x in a[:-1]]
    return 1-sum(a)
MODELS=(
 Model(r"nearest-neighbor random walk on integers with absorbing boundaries at zero and n|gambler's ruin random walk with absorbing boundaries 0 and n",{"n":scalar("upper boundary|n"),"i":scalar("starting state|initial state"),"p":rate("upward step probability|probability of upward step")},{
 r"probability of absorption at upper boundary":out("ruin_probability","solve p h(i+1)+(1-p)h(i-1)=h(i) with h(0)=0,h(n)=1",lambda **v:walk(**v,which="probability"),"rate"),
 r"expected steps before absorption":out("ruin_duration","solve mean hitting-time recurrence with both boundary values zero",lambda **v:walk(**v,which="duration"),units=("steps",))}),
 Model(r"independent bernoulli trials until a run of consecutive successes",{"k":scalar("run length|required consecutive successes"),"p":rate("success probability")},{
 r"expected trial count|expected trials":out("bernoulli_run_wait","first-step recursion for consecutive-success states",wait_run,units=("trials",))}),
 Model(r"fixed sequence of independent bernoulli trials with a target success run",{"k":scalar("run length|required consecutive successes"),"n":scalar("trial count|number of trials"),"p":rate("success probability")},{
 r"probability of at least one target run":out("bernoulli_run_probability","propagate nonabsorbed consecutive-success states across finite trial sequence",run_prob,"rate")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
