# SPDX-License-Identifier: Apache-2.0
"""Compute Borda scores and pairwise majority Copeland scores under zero for ties and plus-minus one for wins-losses."""
from mmlu_r35q_support import *
def calc(A,w):
    scalar_grid(A);matching(A,w);k=len(A[0]);w=ints(w,1,1000000);A=[ints(r,1,k) for r in A]
    if k<2 or any(len(set(r))!=k for r in A):raise ValueError("strict complete rankings")
    B=[0]*k;M=[[0]*k for _ in range(k)]
    for row,weight in zip(A,w):
        for i,v in enumerate(row):
            B[v-1]+=(k-i-1)*weight
            for u in row[i+1:]:M[v-1][u-1]+=weight
    C=[sum((M[i][j]>M[j][i])-(M[i][j]<M[j][i]) for j in range(k)) for i in range(k)]
    return B,M,C, len([i for i in range(k) if C[i]==k-1])
MODELS=(model('finite strict complete ranked ballots with integer voter groups and candidate identifiers',{'A':mat('ranked candidate ballot rows best first matrix'),'w':vec('voter group weights vector')},'ranked_ballot_borda_copeland','Compute Borda scores and pairwise majority Copeland scores under zero for ties and plus-minus one for wins-losses.',calc,
(('borda scores vector', 'vector', False), ('pairwise strict preference counts matrix', 'matrix', False), ('copeland scores vector', 'vector', False), ('condorcet winner count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
