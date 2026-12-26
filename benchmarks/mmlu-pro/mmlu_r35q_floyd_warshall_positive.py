# SPDX-License-Identifier: Apache-2.0
"""All pairs path minima by intermediate vertices; report a specified pair and reachable-pair count."""
from mmlu_r35q_support import *
def calc(A,s,t):
    square(A);n=len(A);s=integer(s,1,n)-1;t=integer(t,1,n)-1
    if any(v<0 for r in A for v in r) or any(A[i][i] for i in range(n)):raise ValueError("loopless positive weights")
    d=[[F(0) if i==j else A[i][j] or None for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] is not None and d[k][j] is not None:
                    v=d[i][k]+d[k][j]
                    if d[i][j] is None or v<d[i][j]:d[i][j]=v
    if d[s][t] is None:raise ValueError("target unreachable")
    v=[d[i][j] for i in range(n) for j in range(n) if i!=j and d[i][j] is not None]
    if not v:raise ValueError("no reachable distinct vertices")
    return d[s][t],len(v),sum(v),max(v)
MODELS=(model('directed finite positive weighted network with zero absent arc for floyd warshall closure',{'A':mat('directed weight matrix'),'s':scalar('source vertex one based'),'t':scalar('target vertex one based')},'floyd_warshall_positive','All pairs path minima by intermediate vertices; report a specified pair and reachable-pair count.',calc,
(('specified shortest distance', 'number', False), ('reachable distinct ordered pair count', 'number', False), ('sum of finite distinct pair shortest distances', 'number', False), ('maximum finite shortest distance', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
