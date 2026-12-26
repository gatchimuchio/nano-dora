# SPDX-License-Identifier: Apache-2.0
"""Compute one synchronous Bellman distance-vector step using all neighbors previous advertised distance vectors."""
from mmlu_r36q_support import *
def calc(C,D):
    square(C);square(D);n=len(C)
    if len(D)!=n or any(C[i][i] or D[i][i] for i in range(n)) or any(x<0 for row in C+D for x in row):raise ValueError("routing matrix")
    V=tuple(tuple(min([D[i][j]]+[C[i][k]+D[k][j] for k in range(n) if C[i][k]]) for j in range(n)) for i in range(n))
    return V,sum(D[i][j]!=V[i][j] for i in range(n) for j in range(n)),sum(sum(row) for row in V)
MODELS=(model('one synchronous nonincreasing distance vector routing relaxation round with unchanged direct link costs and previous finite estimates',{'C':mat('direct positive link cost matrix zero absent'),'D':mat('previous distance vector matrix all finite')},'distance_vector_synchronous_round','Compute one synchronous Bellman distance-vector step using all neighbors previous advertised distance vectors.',calc,
(('next advertised distance matrix', 'matrix', False), ('changed routing entries count', 'number', False), ('sum of all next advertised distances', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
