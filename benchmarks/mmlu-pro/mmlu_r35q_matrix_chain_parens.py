# SPDX-License-Identifier: Apache-2.0
"""Dynamic program minimum scalar multiplications over every split; count optimal trees."""
from mmlu_r35q_support import *
def calc(d):
    d=ints(d,1,10000);n=len(d)-1
    if not 2<=n<=25:raise ValueError("chain size")
    C={(i,i):(0,1) for i in range(n)};K={}
    for l in range(2,n+1):
        for i in range(n-l+1):
            j=i+l-1;w=[]
            for k in range(i,j):
                a,b=C[i,k];c,e=C[k+1,j];w.append((a+c+d[i]*d[k+1]*d[j+1],b*e,k))
            z=min(a for a,b,k in w);C[i,j]=(z,sum(b for a,b,k in w if a==z));K[i,j]=min(k for a,b,k in w if a==z)
    u=sum(d[0]*d[i]*d[i+1] for i in range(1,n))
    return C[0,n-1][0],C[0,n-1][1],K[0,n-1]+1,u,u-C[0,n-1][0]
MODELS=(model('matrix chain multiplication exact optimal parenthesization scalar multiplication cost',{'d':vec('matrix dimension sequence')},'matrix_chain_parens','Dynamic program minimum scalar multiplications over every split; count optimal trees.',calc,
(('minimum scalar multiplication count', 'number', False), ('number of optimal parenthesizations', 'number', False), ('leftmost optimal first split matrix index', 'number', False), ('fully left associated multiplication count', 'number', False), ('cost savings relative to left association', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
