# SPDX-License-Identifier: Apache-2.0
"""Conjugate Bayesian model updates from complete explicit observations."""
from mmlu_r30q_support import *

def beta(a,b,k,n,kind):
    positive(a,b);k=integer(k);n=integer(n)
    if k>n:raise ValueError("successes exceed trials")
    a+=k;b+=n-k
    if kind=="parameters":return (a,b)
    if kind=="variance":return a*b/((a+b)**2*(a+b+1))
    return a/(a+b)

def normal(m0,v0,mean,v,n,kind):
    positive(v0,v);n=integer(n,1)
    var=1/(1/v0+n/v)
    return var if kind=="variance" else var*(m0/v0+n*mean/v)

def gamma(a,b,count,T,kind):
    positive(a,b,T);count=integer(count,0,10**9)
    ap=a+count;bp=b+T
    if kind=="parameters":return (ap,bp)
    return ap/bp if kind=="mean" else ap/bp**2

def dirichlet(a,x,kind):
    if len(a)!=len(x) or min(a)<=0:raise ValueError("valid categorical prior and counts")
    p=tuple(i+integer(j) for i,j in zip(a,x))
    return p if kind=="parameters" else tuple(i/sum(p) for i in p)

MODELS=(
 Model(r"beta-binomial conjugate model for bernoulli observations",{"a":scalar("prior alpha"),"b":scalar("prior beta"),"k":scalar("observed successes"),"n":scalar("observed trials")},{
 r"posterior parameters":out("beta_posterior_parameters","update alpha by successes and beta by failures",lambda **v:beta(**v,kind="parameters"),kind="vector"),
 r"posterior mean|posterior predictive success probability for one trial":out("beta_posterior_mean","posterior alpha divided by posterior parameter sum",lambda **v:beta(**v,kind="mean"),approx=True),
 r"posterior variance":out("beta_posterior_variance","posterior Beta variance formula",lambda **v:beta(**v,kind="variance"),approx=True)}),
 Model(r"normal mean conjugate model with known observation variance",{"m0":scalar("prior mean"),"v0":scalar("prior variance"),"mean":scalar("observed sample mean"),"v":scalar("known observation variance"),"n":scalar("sample size")},{
 r"posterior mean":out("normal_conjugate_mean","precision-weighted mean of prior and observed sample mean",lambda **v:normal(**v,kind="mean")),
 r"posterior variance":out("normal_conjugate_variance","inverse of total prior and likelihood precision",lambda **v:normal(**v,kind="variance"))}),
 Model(r"gamma-poisson conjugate model using shape-rate gamma parameterization",{"a":scalar("prior shape"),"b":scalar("prior rate"),"count":scalar("total observed count"),"T":scalar("total exposure time")},{
 r"posterior parameters":out("gamma_poisson_parameters","add observed event count to shape and exposure to rate",lambda **v:gamma(**v,kind="parameters"),kind="vector"),
 r"posterior rate mean|posterior mean":out("gamma_poisson_mean","posterior shape divided by rate",lambda **v:gamma(**v,kind="mean")),
 r"posterior variance":out("gamma_poisson_variance","posterior shape divided by squared rate",lambda **v:gamma(**v,kind="variance"))}),
 Model(r"dirichlet-multinomial conjugate model",{"a":vec("prior concentration parameters"),"x":vec("observed category counts")},{
 r"posterior concentration parameters":out("dirichlet_posterior_parameters","add observed categorical counts to prior concentration vector",lambda **v:dirichlet(**v,kind="parameters"),kind="vector"),
 r"posterior mean probability vector":out("dirichlet_posterior_mean","normalize updated concentration vector",lambda **v:dirichlet(**v,kind="mean"),kind="vector")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
