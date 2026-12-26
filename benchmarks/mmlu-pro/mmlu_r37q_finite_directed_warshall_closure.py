# SPDX-License-Identifier: Apache-2.0
"""Compute positive length reachability, cycles and number of mutually reachable pairs."""
from mmlu_r37q_support import *
def calc(A):
    graph(A);nn=len(A);d=[list(row) for row in A]
    for k in range(nn):
        for i in range(nn):
            for j in range(nn):d[i][j]=int(d[i][j] or (d[i][k] and d[k][j]))
    return tuple(tuple(r) for r in d),sum(sum(row) for row in d),sum(d[i][i] for i in range(nn)),sum(d[i][j] and d[j][i] for i in range(nn) for j in range(i+1,nn))
MODELS=(model('directed graph with explicitly nonreflexive initial adjacency and warshall closure',{'A':mat('adjacency matrix')},'finite_directed_warshall_closure','Compute positive length reachability, cycles and number of mutually reachable pairs.',calc,(('positive length transitive closure matrix', 'matrix', False), ('reachable ordered pair count', 'number', False), ('vertices on cycles count', 'number', False), ('mutually reachable unordered distinct pairs', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
