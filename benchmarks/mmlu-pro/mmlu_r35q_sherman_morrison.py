# SPDX-License-Identifier: Apache-2.0
"""Exact inverse-vector product and determinant under a rank-one update."""
from mmlu_r35q_support import *
def calc(A,u,v,b):
    square(A);matching(u,v,b)
    x=solve_linear(A,b);z=solve_linear(A,u);d=1+dot(v,z)
    if not d:raise ValueError("singular update")
    w=tuple(a-t*dot(v,x)/d for a,t in zip(x,z))
    return d,determinant(A)*d,w,dot(v,w)
MODELS=(model('invertible square matrix with rank one update using sherman morrison inverse',{'A':mat('base square matrix'),'u':vec('update left vector'),'v':vec('update right vector'),'b':vec('right hand vector')},'sherman_morrison','Exact inverse-vector product and determinant under a rank-one update.',calc,
(('determinant update multiplier', 'number', False), ('updated determinant', 'number', False), ('updated inverse times right hand vector', 'vector', False), ('inner product of right update vector with updated solution', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
