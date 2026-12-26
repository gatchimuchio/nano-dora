# SPDX-License-Identifier: Apache-2.0
"""Subtract separable costs from final sales to determine allocation weights and product profits."""
from mmlu_r34q_support import *
def calc(J,S,C):
    nonnegative(J,*S,*C);matching(S,C);n=tuple(x-y for x,y in zip(S,C));nonnegative(*n);s=sum(n);positive(s)
    a=tuple(J*x/s for x in n);p=tuple(x-y for x,y in zip(n,a))
    return n,tuple(x/s for x in n),a,p,sum(p)
MODELS=(model('joint product cost allocation using relative net realizable values after separable processing',{'J':scalar('total joint processing cost'),'S':vec('product final sales values'),'C':vec('product separable processing costs')},'joint_cost_net_realizable','Subtract separable costs from final sales to determine allocation weights and product profits.',calc,
(('net realizable value vector', 'vector', False), ('relative allocation weight vector', 'vector', False), ('allocated joint cost vector', 'vector', False), ('product net operating profit vector', 'vector', False), ('total operating profit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
