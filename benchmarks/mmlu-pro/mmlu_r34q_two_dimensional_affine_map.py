# SPDX-License-Identifier: Apache-2.0
"""Affine point map, inverse coordinate recovery and signed/unsigned area scales."""
from mmlu_r34q_support import *
def calc(A,b,x,y):
    square(A)
    if len(A)!=2:raise ValueError("planar matrix")
    matching(b,x,y)
    if len(b)!=2:raise ValueError("planar coordinates")
    d=determinant(A)
    if not d:raise ValueError("invertible")
    r=tuple(dot(row,x)+shift for row,shift in zip(A,b));w=solve_linear(A,tuple(v-shift for v,shift in zip(y,b)))
    return r,w,d,abs(d)
MODELS=(model('invertible planar affine coordinate transformation with linear part and translation',{'A':mat('two by two linear matrix'),'b':vec('translation vector'),'x':vec('input point'),'y':vec('target output point')},'two_dimensional_affine_map','Affine point map, inverse coordinate recovery and signed/unsigned area scales.',calc,
(('transformed input point', 'vector', False), ('preimage of target point', 'vector', False), ('signed area scale', 'number', False), ('unsigned area scale', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
