# SPDX-License-Identifier: Apache-2.0
"""Compute signed, absolute and squared status displacement, accounting for size of rank jumps."""
from mmlu_r37q_support import *
def calc(A):
    square(A);A=tuple(ints(row,0,10**9) for row in A);N=sum(map(sum,A));positive(N)
    s=sum((j-i)*x for i,row in enumerate(A) for j,x in enumerate(row));d=sum(abs(j-i)*x for i,row in enumerate(A) for j,x in enumerate(row));q=sum((j-i)**2*x for i,row in enumerate(A) for j,x in enumerate(row))
    mu=F(s,N)
    return mu,F(d,N),F(q,N),F(q,N)-mu*mu
MODELS=(model('ordered origin destination rank transition counts with unit steps between adjacent ranks',{'A':mat('origin row destination column count matrix')},'social_rank_mobility_distance','Compute signed, absolute and squared status displacement, accounting for size of rank jumps.',calc,(('signed mean rank displacement', 'number', False), ('mean absolute rank displacement', 'number', False), ('mean squared rank displacement', 'number', False), ('variance of signed rank displacement', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
