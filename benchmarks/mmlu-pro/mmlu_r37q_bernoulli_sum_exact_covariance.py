# SPDX-License-Identifier: Apache-2.0
"""Derive joint binary count distribution, covariance and variance from normalized mass."""
from mmlu_r37q_support import *
def calc(A):
    square(A)
    if len(A)!=2:raise ValueError("binary table")
    total_prob(tuple(x for row in A for x in row));a,b=A[0];c,d=A[1];p=c+d;q=b+d
    covar=d-p*q
    return (a,b+c,d),p+q,covar,p*(1-p)+q*(1-q)+2*covar
MODELS=(model('joint binary events specified by a four cell probability matrix',{'A':mat('joint probability matrix in zero one order')},'bernoulli_sum_exact_covariance','Derive joint binary count distribution, covariance and variance from normalized mass.',calc,(('sum distribution from zero through two', 'vector', False), ('sum expectation', 'number', False), ('indicator covariance', 'number', False), ('sum variance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
