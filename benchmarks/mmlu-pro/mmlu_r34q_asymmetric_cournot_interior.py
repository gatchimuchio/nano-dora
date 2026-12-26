# SPDX-License-Identifier: Apache-2.0
"""Interior first-order conditions jointly give price and output from unequal cost vector."""
from mmlu_r34q_support import *
def calc(a,b,c):
    positive(a,b);nonnegative(*c)
    if len(c)<2:raise ValueError("multiple firms")
    p=(a+sum(c))/(len(c)+1);q=tuple((p-x)/b for x in c);positive(*q);Q=sum(q)
    return p,q,Q,tuple((p-x)*y for x,y in zip(c,q)),b*Q*Q/2
MODELS=(model('linear inverse demand cournot competition with asymmetric constant firm marginal costs and all firms producing positive quantities',{'a':scalar('inverse demand intercept'),'b':scalar('positive inverse demand slope coefficient'),'c':vec('firm marginal costs')},'asymmetric_cournot_interior','Interior first-order conditions jointly give price and output from unequal cost vector.',calc,
(('equilibrium market price', 'number', False), ('firm output vector', 'vector', False), ('total market output', 'number', False), ('firm operating profit vector excluding fixed costs', 'vector', False), ('consumer surplus', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
