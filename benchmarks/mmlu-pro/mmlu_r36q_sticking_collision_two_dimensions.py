# SPDX-License-Identifier: Apache-2.0
"""Conserve planar momentum and compute kinetic energy lost on sticking."""
from mmlu_r36q_support import *
def calc(m,n,u,v):
    positive(m,n);matching(u,v)
    if len(u)!=2:raise ValueError("plane")
    p=tuple(m*x+n*y for x,y in zip(u,v));w=tuple(q/(m+n) for q in p);a=(m*dot(u,u)+n*dot(v,v))/2;b=(m+n)*dot(w,w)/2
    return p,w,a,b,a-b
MODELS=(model('isolated perfectly inelastic planar collision of two bodies that stick',{'m':scalar('first mass kilograms'),'n':scalar('second mass kilograms'),'u':vec('first planar velocity components meters per second'),'v':vec('second planar velocity components meters per second')},'sticking_collision_two_dimensions','Conserve planar momentum and compute kinetic energy lost on sticking.',calc,
(('total momentum component vector', 'vector', False), ('common velocity component vector', 'vector', False), ('initial kinetic energy joules', 'number', False), ('final kinetic energy joules', 'number', False), ('lost kinetic energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
