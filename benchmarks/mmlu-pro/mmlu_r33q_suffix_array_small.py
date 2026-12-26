# SPDX-License-Identifier: Apache-2.0
"""Lexicographic suffix array, adjacent LCP and distinct contiguous subsequences."""
from mmlu_r33q_support import *
def calc(t,k):
    t=ints(t,-10**8,10**8);n=len(t);k=integer(k,1,n)
    if n>150:raise ValueError("suffix budget")
    sa=tuple(sorted(range(n),key=lambda i:t[i:]));lc=[]
    for i,j in zip(sa,sa[1:]):
        h=0
        while max(i,j)+h<n and t[i+h]==t[j+h]:h+=1
        lc.append(h)
    return tuple(i+1 for i in sa),tuple(lc),n*(n+1)//2-sum(lc),max(lc,default=0),sa.index(k-1)+1
MODELS=(model('lexicographic suffix array for finite integer symbol sequence without appended sentinel',{"t":vec("sequence symbols"),"k":scalar("specified one based suffix start")},'suffix_array_small','Lexicographic suffix array, adjacent LCP and distinct contiguous subsequences.',calc,
(('one based suffix array', 'vector', False), ('adjacent longest common prefix length vector', 'vector', False), ('count of distinct nonempty contiguous symbol strings', 'number', False), ('longest repeated contiguous string length', 'number', False), ('one based suffix array rank of specified start', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
