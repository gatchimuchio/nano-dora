# SPDX-License-Identifier: Apache-2.0
"""exact erlang c, erlang b and finite capacity stationary m/m/1."""
from mmlu_r31q_support import *
def erlang(lam,mu,c,loss):
    positive(lam,mu);integer(c,1,50);c=int(c);a=lam/mu;rho=a/c
    terms=[a**n/math.factorial(n) for n in range(c+1)]
    if loss:
        return terms[-1]/sum(terms),
    if rho>=1:raise ValueError("unstable queue")
    p0=1/(sum(terms[:-1])+terms[-1]/(1-rho));pwait=terms[-1]*p0/(1-rho);wq=pwait/(c*mu-lam)
    return p0,pwait,wq,lam*wq,wq+1/mu,rho
def finite(lam,mu,k):
    positive(lam,mu);integer(k,1,100);rho=lam/mu
    weights=[rho**i for i in range(int(k)+1)];z=sum(weights)
    p0=1/z;pk=weights[-1]/z;th=lam*(1-pk);N=sum(i*w for i,w in enumerate(weights))/z
    return p0,pk,th,N,N/th
base={"lam":scalar("arrival rate per hour"),"mu":scalar("service rate per server per hour")}
MODELS=(
Model(r"erlang c m/m/c queue with infinite waiting capacity", {**base,"c":scalar("number of identical servers")},{q:out("erlang_c_"+str(i),"normalize birth-death stationary probabilities; derive queue time by erlang c and little law.",lambda i=i,**k:erlang(**k,loss=False)[i],kind) for i,(q,kind) in enumerate((("probability system is empty","rate"),("probability arrival must wait","rate"),("mean waiting time before service in hours","number"),("mean queue length excluding service","number"),("mean total time in system in hours","number"),("utilization per server","rate")))}),
Model(r"erlang b m/m/c/c loss system with no waiting room",{**base,"c":scalar("number of identical servers")},{r"probability of blocking":out("erlang_b_blocking","normalize truncated poisson weights.",lambda **k:erlang(**k,loss=True)[0],"rate")}),
Model(r"finite capacity m/m/1/k queue with blocked arrivals",{**base,"k":scalar("maximum system population including service")},{q:out("finite_queue_"+str(i),"normalize truncated geometric stationary weights and use admitted flow.",lambda i=i,**k:finite(**k)[i],kind) for i,(q,kind) in enumerate((("probability system is empty","rate"),("probability of blocking","rate"),("effective admitted arrival rate per hour","number"),("mean number in system","number"),("mean time in system for admitted arrivals in hours","number")))}))
def infer(question,choices):return infer_models(question,choices,MODELS)
