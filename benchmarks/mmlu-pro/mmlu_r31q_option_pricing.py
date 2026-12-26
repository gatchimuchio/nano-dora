# SPDX-License-Identifier: Apache-2.0
"""european option parity and black-scholes benchmark formula in stated assumptions."""
from mmlu_r31q_support import *
def parity(spot,strike,disc,premium,from_put):
    positive(spot,strike,disc);nonnegative(premium)
    if disc>1:raise ValueError("discount factor")
    result=premium+(spot-strike*disc)*(1 if from_put else -1)
    if result<0:raise ValueError("infeasible premium")
    return result
def bs(spot,strike,time,r,vol):
    positive(spot,strike,time,vol)
    s,k,t,rf,v=map(float,(spot,strike,time,r,vol))
    if max(s,k,t,v)>1e8 or abs(rf*t)>100:raise ValueError("numeric bounds")
    d1=(math.log(s/k)+(rf+v*v/2)*t)/(v*math.sqrt(t));d2=d1-v*math.sqrt(t)
    N=lambda d:(1+math.erf(d/math.sqrt(2)))/2
    disc=math.exp(-rf*t)
    return s*N(d1)-k*disc*N(d2),k*disc*N(-d2)-s*N(-d1),N(d1),N(d1)-1,math.exp(-d1*d1/2)/(math.sqrt(2*math.pi)*s*v*math.sqrt(t))
fields={"spot":cash("underlying spot price"),"strike":cash("strike price"),"disc":scalar("discount factor to maturity")}
MODELS=(
Model(r"european put call parity for a nondividend underlying at identical strike and maturity",{**fields,"premium":cash("put option premium")},{r"call option premium":out("european_parity_call","c=p+s-kd.",lambda **k:parity(**k,from_put=True),"cash")}),
Model(r"european put call parity for a nondividend underlying at identical strike and maturity",{**fields,"premium":cash("call option premium")},{r"put option premium":out("european_parity_put","p=c-s+kd.",lambda **k:parity(**k,from_put=False),"cash")}),
Model(r"black scholes model for european options on an underlying with no dividends",{"spot":cash("underlying spot price"),"strike":cash("strike price"),"time":scalar("time to maturity in years"),"r":rate("continuously compounded annual risk free rate"),"vol":rate("annual volatility")},{q:out("black_scholes_"+str(i),"evaluate d1, d2 and standard normal distribution.",lambda i=i,**k:bs(**k)[i],kind,approx=True) for i,(q,kind) in enumerate((("call option premium","cash"),("put option premium","cash"),("call delta","number"),("put delta","number"),("option gamma","number")))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
