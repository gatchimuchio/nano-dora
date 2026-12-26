# SPDX-License-Identifier: Apache-2.0
"""Expand around every odd/even palindrome center, count nonempty palindrome occurrences and longest tied start."""
from mmlu_r35q_support import *
def calc(v):
    v=ints(v,0,100000);n=len(v)
    if not n:raise ValueError("nonempty symbols")
    k=0;b=0;s=n
    for i in range(n):
        for l,r in ((i,i),(i,i+1)):
            while 0<=l and r<n and v[l]==v[r]:
                k+=1;j=r-l+1
                if j>b or j==b and l<s:b=j;s=l
                l-=1;r+=1
    return b,s+1,k,tuple(v[s:s+b])
MODELS=(model('finite numeric symbol vector longest contiguous palindromic segment',{'v':vec('ordered symbol vector')},'longest_palindrome_dp','Expand around every odd/even palindrome center, count nonempty palindrome occurrences and longest tied start.',calc,
(('longest palindrome length', 'number', False), ('earliest longest start one based', 'number', False), ('palindromic segment occurrence count', 'number', False), ('earliest longest palindrome symbols', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
