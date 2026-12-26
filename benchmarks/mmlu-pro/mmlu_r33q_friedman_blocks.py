# SPDX-License-Identifier: Apache-2.0
"""Friedman rank-sum statistic for matched blocks with tie correction."""
from mmlu_r33q_support import *
def calc(x):
    scalar_grid(x);n,k=len(x),len(x[0])
    if n<2 or k<2:raise ValueError("replication")
    rs=tuple(ranks(r) for r in x);s=tuple(sum(c) for c in zip(*rs));q=F(12,n*k*(k+1))*sum(z*z for z in s)-3*n*(k+1)
    ties=sum(sum(r.count(v)**3-r.count(v) for v in set(r)) for r in x)
    correction=1-F(ties,n*(k**3-k));positive(correction)
    q/=correction
    return s,tuple(z/n for z in s),q,q/(n*(k-1)),k-1
MODELS=(model('friedman randomized complete block rank test with treatments in columns',{"x":mat("block observations matrix")},'friedman_blocks','Friedman rank-sum statistic for matched blocks with tie correction.',calc,
(('treatment rank sums', 'vector', False), ('mean treatment ranks', 'vector', False), ('friedman chi square statistic', 'number', False), ('kendall coefficient of concordance', 'number', False), ('asymptotic degrees of freedom', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
