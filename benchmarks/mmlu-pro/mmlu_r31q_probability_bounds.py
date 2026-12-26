# SPDX-License-Identifier: Apache-2.0
"""Certified Markov, Chebyshev, Cantelli and union/Bonferroni bounds."""
from mmlu_r31q_support import *
def markov(m,t):
    nonnegative(m);positive(t);return min(F(1),m/t)
def cheb(v,t,one):
    nonnegative(v);positive(t)
    return min(F(1),v/(v+t*t) if one else v/(t*t))
def union(p,mode):
    probability(*p)
    return min(F(1),sum(p)) if mode=="upper" else max(p)
def bonf(p,a):
    n=len(p);probability(*p)
    if len(a)!=n*(n-1)//2:raise ValueError("one unordered pair intersection per pair required")
    k=0
    for i in range(n):
        for j in range(i+1,n):
            if not max(F(0),p[i]+p[j]-1)<=a[k]<=min(p[i],p[j]):raise ValueError("intersection inconsistent")
            k+=1
    return max(F(0),sum(p)-sum(a))
MODELS=(
 Model(r"markov inequality for a nonnegative random variable",{"m":scalar("mean|expectation"),"t":scalar("positive threshold|threshold")},{
 r"upper bound on probability of reaching or exceeding threshold":out("markov_bound","min(1, E[X]/threshold)",markov,"rate")}),
 Model(r"two-sided chebyshev inequality for a random variable",{"v":scalar("variance"),"t":scalar("positive deviation|deviation")},{
 r"upper bound on probability of absolute deviation at least threshold":out("chebyshev_bound","min(1, variance/deviation^2)",lambda **v:cheb(**v,one=False),"rate")}),
 Model(r"one-sided cantelli inequality",{"v":scalar("variance"),"t":scalar("positive deviation|deviation")},{
 r"upper bound on probability of upward deviation at least threshold":out("cantelli_bound","variance/(variance+deviation^2)",lambda **v:cheb(**v,one=True),"rate")}),
 Model(r"events with known marginal probabilities and no dependence assumptions",{"p":vec("event probabilities|marginal probabilities")},{
 r"union bound upper probability":out("union_upper","min(1,sum individual probabilities)",lambda **v:union(**v,mode="upper"),"rate"),
 r"union lower probability bound from marginals only":out("union_lower","maximum of individual event probabilities",lambda **v:union(**v,mode="lower"),"rate")}),
 Model(r"second-order bonferroni lower bound with pair intersections in lexicographic order",{"p":vec("marginal probabilities"),"a":vec("pair intersection probabilities")},{
 r"union probability lower bound":out("bonferroni_lower","sum marginals minus all distinct pair intersections, clipped at zero",bonf,"rate")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
