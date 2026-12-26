# SPDX-License-Identifier: Apache-2.0
"""Each item is independently measured at lower cost and net realizable value after completion and selling deductions."""
from mmlu_r35q_support import *
def calc(q,c,p,s):
    matching(q,c,p,s);nonnegative(*q,*c,*p,*s);n=[x-y for x,y in zip(p,s)]
    if min(n)<0:raise ValueError("nonnegative net realizable value scope")
    v=[k*min(a,b) for k,a,b in zip(q,c,n)];C=dot(q,c)
    return n,v,sum(v),C-sum(v),C
MODELS=(model('abstract itemwise lower of cost and net realizable value inventory measurement',{'q':vec('item quantities vector'),'c':vec('unit inventory cost vector'),'p':vec('expected unit selling price vector'),'s':vec('unit completion plus selling cost vector')},'inventory_itemwise_nrv','Each item is independently measured at lower cost and net realizable value after completion and selling deductions.',calc,
(('item unit net realizable values vector', 'vector', False), ('item measured inventory carrying amounts vector', 'vector', False), ('total measured carrying value', 'number', False), ('inventory write down expense', 'number', False), ('inventory original carrying cost', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
