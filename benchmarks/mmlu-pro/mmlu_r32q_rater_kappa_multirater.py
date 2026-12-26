# SPDX-License-Identifier: Apache-2.0
"""Fleiss chance-adjusted agreement for equal raters per item."""
from mmlu_r32q_support import *
def fleiss(A):
    scalar_grid(A);N=len(A);k=len(A[0]);r=sum(A[0])
    if k<2 or r<2 or any(sum(x)!=r for x in A):raise ValueError("equal raters per target")
    for x in A:ints(x,0,1000000)
    p=tuple(sum(row[j] for row in A)/(N*r) for j in range(k))
    P=tuple(sum(x*(x-1) for x in row)/(r*(r-1)) for row in A)
    po=mean(P);pe=dot(p,p)
    if pe==1:raise ValueError("undefined kappa")
    return p,P,po,pe,(po-pe)/(1-pe)
MODELS=(model(r"fleiss multi-rater agreement for nominal categories with equal ratings per target",{"A":mat("target by category count matrix")},"fleiss_kappa","Per-target agreeing ordered rating pairs corrected by pooled marginal category probabilities.",fleiss,(
("pooled category proportion vector","vector",False),("per-target agreement vector","vector",False),("mean observed agreement","rate",False),("chance expected agreement","rate",False),("fleiss kappa","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
