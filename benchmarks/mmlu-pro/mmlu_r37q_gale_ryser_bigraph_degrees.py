# SPDX-License-Identifier: Apache-2.0
"""Check Gale Ryser inequalities and total balance without constructing a particular graph."""
from mmlu_r37q_support import *
def calc(a,b):
    a=tuple(sorted(ints(a,0,len(b)),reverse=True));b=tuple(sorted(ints(b,0,len(a)),reverse=True))
    if not a or not b:raise ValueError("empty side")
    slack=tuple(sum(min(k,t) for t in b)-sum(a[:k]) for k in range(1,len(a)+1))
    valid=sum(a)==sum(b) and min(slack)>=0
    return int(valid),sum(a),sum(b),slack
MODELS=(model('bipartite simple graphical degree sequences with side lengths given',{'a':vec('left degree vector'),'b':vec('right degree vector')},'gale_ryser_bigraph_degrees','Check Gale Ryser inequalities and total balance without constructing a particular graph.',calc,(('graphical indicator', 'number', False), ('left edge total', 'number', False), ('right edge total', 'number', False), ('gale ryser slack vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
