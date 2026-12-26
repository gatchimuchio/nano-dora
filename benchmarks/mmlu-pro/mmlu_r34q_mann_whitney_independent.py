# SPDX-License-Identifier: Apache-2.0
"""Combined midranks, two U statistics and probability of superior observation with half-weighted ties."""
from mmlu_r34q_support import *
def calc(a,b):
    positive(len(a),len(b));r=ranks(tuple(a)+tuple(b));s=sum(r[:len(a)]);t=sum(r[len(a):]);u=s-F(len(a)*(len(a)+1),2);v=len(a)*len(b)-u
    return s,t,u,v,u/(len(a)*len(b))
MODELS=(model('two independent ordinal samples for mann whitney u using combined midranks',{'a':vec('first sample observations'),'b':vec('second sample observations')},'mann_whitney_independent','Combined midranks, two U statistics and probability of superior observation with half-weighted ties.',calc,
(('first sample rank sum', 'number', False), ('second sample rank sum', 'number', False), ('first mann whitney u value', 'number', False), ('second mann whitney u value', 'number', False), ('first sample common language superiority probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
