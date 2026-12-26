# SPDX-License-Identifier: Apache-2.0
"""Damped stochastic link iteration and unique stationary personalized distribution."""
from mmlu_r33q_support import *
def calc(P,v,x,d):
    square(P);matching(P[0],v,x);total_prob(v);total_prob(x)
    for r in P:total_prob(r)
    probability(d);positive(1-d);n=len(P)
    if n>12:raise ValueError("matrix budget")
    pt=transpose(P);A=tuple(tuple((F(1) if i==j else F(0))-d*pt[i][j] for j in range(n)) for i in range(n))
    stationary=solve_linear(A,tuple((1-d)*z for z in v))
    def step(w):return tuple(d*dot(r,w)+(1-d)*t for r,t in zip(pt,v))
    a=step(x);b=step(a);return a,b,stationary,max(stationary),sum(abs(u-w) for u,w in zip(a,stationary))
MODELS=(model('personalized pagerank with row stochastic link transition matrix and constant teleportation vector',{"P":mat("link transition matrix"),"v":vec("teleportation probability vector"),"x":vec("initial rank probability vector"),"d":rate("link following probability")},'personalized_pagerank','Damped stochastic link iteration and unique stationary personalized distribution.',calc,
(('rank probability vector after one iteration', 'vector', False), ('rank probability vector after two iterations', 'vector', False), ('stationary rank probability vector', 'vector', False), ('largest stationary rank probability', 'number', False), ('l1 distance after first iteration from stationarity', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
