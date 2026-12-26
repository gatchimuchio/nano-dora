# SPDX-License-Identifier: Apache-2.0
"""Unnormalized Gram-Schmidt, basis Gram determinant and projection residual."""
from mmlu_r31q_support import *
from mmlu_finite_models import determinant

def orth(b):
    if not b or len(b)>len(b[0]):raise ValueError("independent row basis")
    u=[]
    for row in b:
        v=list(row)
        for x in u:
            r=dot(row,x)/dot(x,x)
            v=[bounded(y-r*z) for y,z in zip(v,x)]
        if not any(v):raise ValueError("dependent row basis")
        u.append(tuple(v))
    return tuple(u)
def squared_volume(b):
    if len(b)>len(b[0]):return 0
    return determinant(tuple(tuple(dot(x,y) for y in b) for x in b))
def project(b,x,kind):
    if len(b[0])!=len(x):raise ValueError("dimension")
    u=orth(b)
    a=[F(0)]*len(x)
    for r in u:
        c=dot(x,r)/dot(r,r);a=[z+c*y for z,y in zip(a,r)]
    if kind=="projection":return tuple(a)
    return sum((v-w)**2 for v,w in zip(x,a))
MODELS=(
 Model(r"ordered independent real row vectors for unnormalized gram-schmidt",{"b":mat("row vector matrix|row basis matrix|input vectors")},{
 r"orthogonalized row matrix|gram-schmidt output":out("gram_schmidt_rows","subtract projections onto preceding orthogonal rows without normalization",orth,"matrix"),
 r"squared parallelotope volume|gram determinant":out("gram_volume_squared","determinant of pairwise inner-product matrix",squared_volume)}),
 Model(r"orthogonal decomposition using an independent real row basis",{"b":mat("row basis matrix"),"x":vec("target vector")},{
 r"orthogonal residual squared norm":out("gram_schmidt_residual","orthogonalize basis then subtract projection and compute residual norm squared",lambda **v:project(**v,kind="residual")),
 r"projected vector":out("gram_schmidt_projection","sum pairwise orthogonal components of target",lambda **v:project(**v,kind="projection"),"vector")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
