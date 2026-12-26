# SPDX-License-Identifier: Apache-2.0
"""Use interval dynamic programming allowing deletions rather than requiring a contiguous palindrome."""
from mmlu_r36q_support import *
def calc(x):
    n=len(x)
    if not 1<=n<=100:raise ValueError("sequence length")
    d=[[0]*n for _ in x]
    for i in range(n-1,-1,-1):
        d[i][i]=1
        for j in range(i+1,n):
            d[i][j]=2+(d[i+1][j-1] if j>i+1 else 0) if x[i]==x[j] else max(d[i+1][j],d[i][j-1])
    return d[0][-1],n-d[0][-1],tuple(d[0]),tuple(d[i][-1] for i in range(n))
MODELS=(model('longest palindromic subsequence of an explicit numeric symbol sequence',{'x':vec('numeric symbol sequence')},'longest_palindromic_subsequence_dp','Use interval dynamic programming allowing deletions rather than requiring a contiguous palindrome.',calc,
(('longest palindromic subsequence length', 'number', False), ('minimum deletions to palindrome', 'number', False), ('all prefix optimal lengths', 'vector', False), ('all suffix optimal lengths', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
