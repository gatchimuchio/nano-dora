# SPDX-License-Identifier: Apache-2.0
"""Hypergeometric absence probability summed over species gives expected rarefied richness; exact pair identity probability."""
from mmlu_r34q_support import *
def calc(v,n,f):
    v=ints(v,1,20000);N=sum(v);n=integer(n,1,min(N,1000));f=integer(f,1,len(v))
    if N>100000 or N<=1:raise ValueError("sampling budget")
    C=math.comb(N,n);absent=tuple(F(binom(N-x,n),C) for x in v);r=tuple(1-a for a in absent)
    same=F(sum(x*(x-1) for x in v),N*(N-1))
    return sum(r),r[f-1],same,1-same,tuple(F(n*x,N) for x in v)
MODELS=(model('finite ecological species abundance vector for individual based sampling without replacement',{'v':vec('species individual abundance vector'),'n':scalar('rarefied sample size'),'f':scalar('focal species one based index')},'ecological_rarefaction','Hypergeometric absence probability summed over species gives expected rarefied richness; exact pair identity probability.',calc,
(('expected rarefied observed species richness', 'number', False), ('focal species representation probability', 'rate', False), ('two distinct randomly drawn individuals same species probability', 'rate', False), ('two distinct randomly drawn individuals different species probability', 'rate', False), ('expected sample abundance vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
