# SPDX-License-Identifier: Apache-2.0
"""Ordinal origin-destination table mobility decomposition."""
from mmlu_r32q_support import *
def mobility(A):
    square(A)
    for r in A:ints(r,0,10**9)
    N=sum(map(sum,A));positive(N)
    imm=sum(r[i] for i,r in enumerate(A))
    up=sum(x for i,r in enumerate(A) for j,x in enumerate(r) if j>i)
    down=N-imm-up
    minMob=sum(abs(sum(r)-sum(A[j][i] for j in range(len(A)))) for i,r in enumerate(A))/2
    return imm/N,up/N,down/N,(N-imm)/N,minMob/N
MODELS=(model(r"intergenerational mobility count table with origin rows destination columns and ascending status categories",{"A":mat("mobility count matrix")},"social_mobility","Diagonal immobility, upper/lower triangles, and minimum marginal structural mobility.",mobility,(
("immobility proportion","rate",False),("upward mobility proportion","rate",False),("downward mobility proportion","rate",False),("total observed mobility proportion","rate",False),("minimum marginal structural mobility proportion","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
