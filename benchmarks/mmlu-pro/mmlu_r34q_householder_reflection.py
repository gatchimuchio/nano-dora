# SPDX-License-Identifier: Apache-2.0
"""Reflect a vector through the hyperplane perpendicular to the normal vector."""
from mmlu_r34q_support import *
def calc(v,n):
    matching(v,n);nn=dot(n,n);positive(nn)
    a=dot(v,n)/nn;r=tuple(x-2*a*y for x,y in zip(v,n))
    return r,a,dot(r,n),dot(r,r),dot(v,r)
MODELS=(model('real householder vector reflection in euclidean coordinates',{'v':vec('original vector'),'n':vec('normal vector')},'householder_reflection','Reflect a vector through the hyperplane perpendicular to the normal vector.',calc,
(('reflected vector', 'vector', False), ('projection scalar along normal', 'number', False), ('reflected inner product with normal', 'number', False), ('reflected squared norm', 'number', False), ('inner product of original and reflected vectors', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
