# SPDX-License-Identifier: Apache-2.0
"""Rencontres numbers via derangement recurrence and binomial choice of fixed positions."""
from mmlu_r36q_support import *
def calc(n,k):
    n=integer(n,1,100);k=integer(k,0,n);d=[1,0]
    for i in range(2,n+1):d.append((i-1)*(d[i-1]+d[i-2]))
    v=math.comb(n,k)*d[n-k]
    return d[n],v,F(v,math.factorial(n))
MODELS=(model('permutations of distinct labeled elements with specified exact fixed point count',{'n':scalar('permutation length'),'k':scalar('exact fixed point count')},'rencontres_fixed_points','Rencontres numbers via derangement recurrence and binomial choice of fixed positions.',calc,
(('derangement count', 'number', False), ('count with specified fixed points', 'number', False), ('probability of specified fixed point count', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
