# SPDX-License-Identifier: Apache-2.0
"""Sequentially blend Gauss Seidel updates with current values using explicit relaxation factor."""
from mmlu_r37q_support import *
def calc(A,b,x,w):
    square(A);nn=len(A);positive(w,2-w)
    if len(b)!=nn or len(x)!=nn or any(not A[i][i] for i in range(nn)):raise ValueError("shape or zero diagonal")
    y=list(x)
    for i in range(nn):
        gs=(b[i]-sum(A[i][j]*y[j] for j in range(nn) if j!=i))/A[i][i]
        y[i]=bounded((1-w)*y[i]+w*gs)
    e=tuple(u-dot(row,y) for row,u in zip(A,b))
    return tuple(y),e,max(abs(a) for a in e),sum((a-b)**2 for a,b in zip(y,x))
MODELS=(model('single successive overrelaxation sweep for a square system in given row order',{'A':mat('coefficient matrix'),'b':vec('right hand vector'),'x':vec('initial guess vector'),'w':scalar('relaxation factor')},'successive_overrelaxation_single_sweep','Sequentially blend Gauss Seidel updates with current values using explicit relaxation factor.',calc,(('updated guess vector', 'vector', False), ('right hand minus matrix product residual vector', 'vector', False), ('residual infinity norm', 'number', False), ('squared update euclidean norm', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
