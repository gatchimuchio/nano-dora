# SPDX-License-Identifier: Apache-2.0
"""Cubic Bezier curve value, first and second derivatives and speed."""
from mmlu_r33q_support import *
def calc(a,b,c,d,t):
    matching(a,b,c,d);probability(t)
    if len(a)!=2:raise ValueError("planar curve")
    u=1-t
    v=tuple(u**3*x+3*u*u*t*y+3*u*t*t*z+t**3*w for x,y,z,w in zip(a,b,c,d))
    p=tuple(3*(u*u*(y-x)+2*u*t*(z-y)+t*t*(w-z)) for x,y,z,w in zip(a,b,c,d))
    q=tuple(6*(u*(z-2*y+x)+t*(w-2*z+y)) for x,y,z,w in zip(a,b,c,d))
    speed=sqrt(dot(p,p));positive(speed)
    return v,p,q,speed,abs(p[0]*q[1]-p[1]*q[0])/speed**3
MODELS=(model('planar cubic bezier polynomial from four control points',{"a":vec("first control point"),"b":vec("second control point"),"c":vec("third control point"),"d":vec("fourth control point"),"t":rate("parameter")},'bezier_cubic','Cubic Bezier curve value, first and second derivatives and speed.',calc,
(('curve coordinates', 'vector', False), ('first derivative vector', 'vector', False), ('second derivative vector', 'vector', False), ('speed', 'number', True), ('unsigned curvature', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
