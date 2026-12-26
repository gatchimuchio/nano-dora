# SPDX-License-Identifier: Apache-2.0
"""Condition on both margins and sum hypergeometric probabilities at or above observed first cell."""
from mmlu_r36q_support import *
def calc(A):
    square(A)
    if len(A)!=2:raise ValueError("two by two")
    a,b=ints(A[0]);c,d=ints(A[1]);N=a+b+c+d;r=a+b;K=a+c
    if not 0<r<N<=1000 or not 0<K<N:raise ValueError("nondegenerate margins")
    den=math.comb(N,r);hi=min(r,K)
    p=lambda i:F(math.comb(K,i)*math.comb(N-K,r-i),den)
    return p(a),sum(p(i) for i in range(a,hi+1)),F(r*K,N)
MODELS=(model('two by two contingency table with fixed margins fisher exact hypergeometric upper tail',{'A':mat('contingency count matrix')},'fisher_exact_upper_tail','Condition on both margins and sum hypergeometric probabilities at or above observed first cell.',calc,
(('probability of observed table', 'rate', False), ('one sided upper tail probability', 'rate', False), ('conditional expected first cell', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
