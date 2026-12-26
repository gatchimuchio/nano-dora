# SPDX-License-Identifier: Apache-2.0
"""Calculate pool cost per driver unit and per-product overhead across independent activities."""
from mmlu_r34q_support import *
def calc(c,d,q):
    scalar_grid(d);matching(c,d);positive(*q);nonnegative(*c)
    if len(d[0])!=len(q) or any(x<0 for r in d for x in r):raise ValueError("driver matrix")
    s=tuple(sum(r) for r in d);positive(*s);r=tuple(x/y for x,y in zip(c,s))
    p=tuple(dot(r,col) for col in zip(*d))
    return r,p,tuple(x/y for x,y in zip(p,q)),sum(p)
MODELS=(model('activity based overhead allocation with activity pools and product driver matrix with fully allocated cost',{'c':vec('activity cost pool amounts'),'d':mat('activity rows product columns driver usage matrix'),'q':vec('product output unit vector')},'activity_based_costing','Calculate pool cost per driver unit and per-product overhead across independent activities.',calc,
(('activity driver rate vector', 'vector', False), ('allocated product overhead vector', 'vector', False), ('allocated unit overhead vector', 'vector', False), ('total allocated overhead', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
