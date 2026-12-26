# SPDX-License-Identifier: Apache-2.0
"""Textbook third-degree price discrimination with separable linear demand curves."""
from mmlu_r33q_support import *
def calc(a,b,c):
    matching(a,b);positive(*b);nonnegative(c)
    if any(x<=c for x in a):raise ValueError("all markets interior")
    q=tuple((x-c)/(2*y) for x,y in zip(a,b));p=tuple(x-y*z for x,y,z in zip(a,b,q))
    return q,p,dot(p,q),sum((x-c)*y for x,y in zip(p,q)),sum(x*y*y/2 for x,y in zip(b,q))
MODELS=(model('third degree price discriminating firm with separate linear inverse demands constant common marginal cost no fixed cost and interior quantities',{"a":vec("market demand intercepts"),"b":vec("market demand slope magnitudes"),"c":scalar("common marginal cost")},'segmented_price_discrimination','Textbook third-degree price discrimination with separable linear demand curves.',calc,
(('quantities by market', 'vector', False), ('prices by market', 'vector', False), ('total revenue', 'number', False), ('total operating profit', 'number', False), ('total consumer surplus', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
