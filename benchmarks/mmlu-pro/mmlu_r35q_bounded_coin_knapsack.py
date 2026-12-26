# SPDX-License-Identifier: Apache-2.0
"""Enumerate finite bounded change ways by dynamic programming and track minimum coin count."""
from mmlu_r35q_support import *
def calc(v,k,a):
    matching(v,k);v=ints(v,1,1000);distinct(v);k=ints(k,0,100);a=integer(a,0,1000)
    n=[0]*(a+1);n[0]=1;m=[None]*(a+1);m[0]=0
    for c,b in zip(v,k):
        N=[0]*(a+1);M=[None]*(a+1)
        for i in range(a+1):
            if n[i]:
                for t in range(min(b,(a-i)//c)+1):
                    j=i+t*c;N[j]+=n[i];z=m[i]+t
                    if M[j] is None or z<M[j]:M[j]=z
        n,m=N,M
    if m[a] is None:raise ValueError("target unreachable")
    return n[a],m[a],sum(x>0 for x in n),sum(n)
MODELS=(model('bounded integer coin assortment with distinct denominations and limited counts',{'v':vec('coin denominations vector'),'k':vec('available coin counts'),'a':scalar('target monetary amount')},'bounded_coin_knapsack','Enumerate finite bounded change ways by dynamic programming and track minimum coin count.',calc,
(('number of feasible unordered combinations', 'number', False), ('minimum number of coins', 'number', False), ('reachable monetary amounts through target inclusive', 'number', False), ('total unordered combinations of amounts zero through target', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
