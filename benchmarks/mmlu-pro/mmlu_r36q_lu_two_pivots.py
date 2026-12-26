# SPDX-License-Identifier: Apache-2.0
"""Doolittle decomposition of a nonsingular two by two matrix and exact forward/back substitution."""
from mmlu_r36q_support import *
def calc(A,b):
    square(A)
    if len(A)!=2 or len(b)!=2:raise ValueError("dimension")
    a,c=A[0];d,e=A[1]
    if not a:raise ValueError("zero first pivot")
    m=d/a;u=e-m*c
    if not u:raise ValueError("singular factorization")
    y=(b[0],b[1]-m*b[0]);x2=y[1]/u
    return ((1,0),(m,1)),((a,c),(0,u)),y,((y[0]-c*x2)/a,x2)
MODELS=(model('two by two matrix with nonzero first pivot and no row exchange for lu factorization',{'A':mat('coefficient matrix'),'b':vec('right hand vector')},'lu_two_pivots','Doolittle decomposition of a nonsingular two by two matrix and exact forward/back substitution.',calc,
(('unit lower triangular factor', 'matrix', False), ('upper triangular factor', 'matrix', False), ('forward substitution vector', 'vector', False), ('system solution vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
