# SPDX-License-Identifier: Apache-2.0
"""Exact CYK dynamic program counts binary parse trees over each interval; production rows specify lexical or binary rules."""
from mmlu_r34q_support import *
def calc(B,T,w,s):
    scalar_grid(B);scalar_grid(T)
    if len(B[0])!=3 or len(T[0])!=2 or len(w)>25 or not w:raise ValueError("CNF format")
    B=tuple(ints(r,1,1000) for r in B);T=tuple(ints(r,1,1000) for r in T);w=ints(w,1,1000);s=integer(s,1,1000)
    distinct(B);distinct(T);n=len(w);D={}
    for i,a in enumerate(w):
        D[i,i+1]={x:1 for x,t in T if t==a}
    for l in range(2,n+1):
        for i in range(n-l+1):
            j=i+l;d={}
            for k in range(i+1,j):
                for a,b,c in B:
                    z=D[i,k].get(b,0)*D[k,j].get(c,0)
                    if z:
                        d[a]=d.get(a,0)+z
                        if d[a]>10**18:raise ValueError("parse count budget")
            D[i,j]=d
    return D[0,n].get(s,0),tuple(D[0,i].get(s,0) for i in range(1,n+1)),sum(d.get(s,0) for d in D.values()),sum(len(d) for d in D.values())
MODELS=(model('finite chomsky normal form grammar with integer indexed symbols for cyk parse counting',{'B':mat('binary production triple matrix'),'T':mat('lexical production pair matrix'),'w':vec('terminal symbol word vector'),'s':scalar('start nonterminal id')},'cyk_parse_counts','Exact CYK dynamic program counts binary parse trees over each interval; production rows specify lexical or binary rules.',calc,
(('full word start parse tree count', 'number', False), ('prefix start parse counts vector', 'vector', False), ('total start parse trees across all nonempty spans', 'number', False), ('number of chart span and nonterminal entries with positive counts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
