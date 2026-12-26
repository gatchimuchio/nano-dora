# SPDX-License-Identifier: Apache-2.0
"""KMP prefix failure function and exact overlapping pattern matches."""
from mmlu_r33q_support import *
def calc(p,t):
    p,t=ints(p,-10**8,10**8),ints(t,-10**8,10**8)
    if not p or len(p)+len(t)>500:raise ValueError("bounded sequence")
    pi=[0]*len(p)
    for i in range(1,len(p)):
        j=pi[i-1]
        while j and p[i]!=p[j]:j=pi[j-1]
        if p[i]==p[j]:j+=1
        pi[i]=j
    j=0;hits=[]
    for i,x in enumerate(t):
        while j and x!=p[j]:j=pi[j-1]
        if x==p[j]:j+=1
        if j==len(p):hits.append(i-len(p)+2);j=pi[j-1]
    borders=[];j=pi[-1]
    while j:borders.append(j);j=pi[j-1]
    return tuple(pi),tuple(hits),len(hits),tuple(sorted(borders)),max(pi)
MODELS=(model('knuth morris pratt pattern matching on integer symbol sequences with overlap allowed',{"p":vec("pattern symbols"),"t":vec("text symbols")},'kmp_symbol_sequence','KMP prefix failure function and exact overlapping pattern matches.',calc,
(('pattern prefix function vector', 'vector', False), ('one based occurrence starting indices', 'vector', False), ('number of overlapping occurrences', 'number', False), ('increasing proper nonempty border length vector', 'vector', False), ('maximum prefix function value', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
