# SPDX-License-Identifier: Apache-2.0
"""Population accounting and age-standardized rate computation."""
from mmlu_r30q_support import *

def pop(p,b,d,i,e,kind):
    vals=[integer(x,0,10**12) for x in (p,b,d,i,e)]
    p,b,d,i,e=vals
    net=b-d+i-e;final=p+net
    if final<0 or p==0:raise ValueError("invalid population")
    return {"final":final,"natural":b-d,"net":i-e,"growth":F(net,p)}[kind]

def standardized(r,w):
    if len(r)!=len(w) or min(r)<0 or min(w)<0 or sum(w)<=0:raise ValueError("valid strata needed")
    return sum(x*y for x,y in zip(r,w))/sum(w)

def smratio(o,e):
    nonnegative(o);positive(e)
    return o/e

MODELS=(
 Model(r"population accounting over one interval|demographic balance over one interval",{"p":scalar("initial population"),"b":scalar("births"),"d":scalar("deaths"),"i":scalar("immigrants"),"e":scalar("emigrants")},{
 r"final population|ending population":out("demographic_population","initial plus births minus deaths plus net migration",lambda **v:pop(**v,kind="final")),
 r"natural increase":out("demographic_natural","births less deaths",lambda **v:pop(**v,kind="natural")),
 r"net migration":out("demographic_migration","immigration less emigration",lambda **v:pop(**v,kind="net")),
 r"population growth rate":out("demographic_growth","net demographic change divided by initial population",lambda **v:pop(**v,kind="growth"),kind="rate")}),
 Model(r"direct age standardization|direct standardization of rates",{"r":vec("age-specific rates|stratum rates"),"w":vec("standard population counts|standard stratum weights")},{
 r"(?:directly )?(?:age-)?standardized rate":out("direct_standardization","weighted average of stratum rates using fixed standard population",standardized,approx=True)}),
 Model(r"indirect mortality standardization",{"o":scalar("observed deaths"),"e":scalar("expected deaths")},{
 r"standardized mortality ratio":out("standardized_mortality_ratio","observed deaths divided by expected deaths",smratio,approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
