# SPDX-License-Identifier: Apache-2.0
"""Decompose observed regional industry employment change into national, industry mix and competitive components."""
from mmlu_r34q_support import *
def calc(e,g,n,r):
    matching(e,n,r);nonnegative(*e)
    if any(x< -1 for x in (g,*n,*r)):raise ValueError("employment nonnegative")
    N=tuple(x*g for x in e);M=tuple(x*(y-g) for x,y in zip(e,n));C=tuple(x*(z-y) for x,y,z in zip(e,n,r))
    return N,M,C,sum(N),sum(M),sum(C),dot(e,r)
MODELS=(model('regional employment shift share decomposition with national aggregate and industry growth rates for common horizon',{'e':vec('base regional industry employment'),'g':rate('national aggregate proportional employment growth'),'n':vec('national industry growth rates'),'r':vec('regional industry growth rates')},'employment_shift_share','Decompose observed regional industry employment change into national, industry mix and competitive components.',calc,
(('national growth component vector', 'vector', False), ('industry mix component vector', 'vector', False), ('regional competitive component vector', 'vector', False), ('total national component', 'number', False), ('total industry mix component', 'number', False), ('total regional competitive component', 'number', False), ('observed regional employment change', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
