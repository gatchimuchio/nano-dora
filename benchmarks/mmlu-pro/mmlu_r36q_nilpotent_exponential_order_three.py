# SPDX-License-Identifier: Apache-2.0
"""Nilpotent order at most three truncates the matrix exponential exactly."""
from mmlu_r36q_support import *
def calc(A,t,x):
    square(A);n=len(A)
    if len(x)!=n:raise ValueError("dimension")
    B=matmul(A,A);C=matmul(B,A)
    if any(v for row in C for v in row):raise ValueError("generator cube nonzero")
    E=tuple(tuple(int(i==j)+t*A[i][j]+t*t*B[i][j]/2 for j in range(n)) for i in range(n))
    v=tuple(dot(row,x) for row in E)
    return E,v,tuple(dot(row,v) for row in A)
MODELS=(model('matrix exponential of generator whose cube is zero',{'A':mat('generator matrix'),'t':scalar('elapsed scalar time'),'x':vec('initial column vector')},'nilpotent_exponential_order_three','Nilpotent order at most three truncates the matrix exponential exactly.',calc,
(('matrix exponential', 'matrix', False), ('evolved vector', 'vector', False), ('instantaneous derivative vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
