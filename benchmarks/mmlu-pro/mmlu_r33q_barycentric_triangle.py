# SPDX-License-Identifier: Apache-2.0
"""Affine barycentric coordinates, subareas and interpolation in a triangle."""
from mmlu_r33q_support import *
def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def calc(a,b,c,p,v):
    matching(a,b,c,p)
    if len(a)!=2 or len(v)!=3:raise ValueError("planar triangle")
    d=cross(a,b,c)
    if d==0:raise ValueError("degenerate")
    l=(cross(p,b,c)/d,cross(a,p,c)/d,cross(a,b,p)/d)
    probability(*l)
    positive(*l)
    return l,abs(d)/2,abs(cross(a,b,p))/2,dot(l,v),min(l)
MODELS=(model('barycentric interpolation of an interior point in a nondegenerate planar triangle',{"a":vec("vertex a coordinates"),"b":vec("vertex b coordinates"),"c":vec("vertex c coordinates"),"p":vec("target point coordinates"),"v":vec("vertex scalar values in abc order")},'barycentric_triangle','Affine barycentric coordinates, subareas and interpolation in a triangle.',calc,
(('barycentric coordinates in abc order', 'vector', False), ('triangle area', 'number', False), ('area of triangle abp', 'number', False), ('linearly interpolated scalar value', 'number', False), ('minimum barycentric coordinate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
