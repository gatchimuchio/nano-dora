# SPDX-License-Identifier: Apache-2.0
"""Use midpoint symmetric decomposition, splitting cross terms equally into price and volume effects."""
from mmlu_r37q_support import *
def calc(p,q,P,Q):
    matching(p,q,P,Q);positive(*p,*P);nonnegative(*q,*Q)
    dp=sum((b-a)*(x+y)/2 for a,b,x,y in zip(p,P,q,Q))
    dq=sum((y-x)*(a+b)/2 for a,b,x,y in zip(p,P,q,Q))
    return dp,dq,dp+dq,dot(P,Q)
MODELS=(model('two period commodity expenditure decomposition with symmetric price and quantity averages',{'p':vec('base price vector'),'q':vec('base quantity vector'),'P':vec('current price vector'),'Q':vec('current quantity vector')},'symmetric_price_volume_change_decomposition','Use midpoint symmetric decomposition, splitting cross terms equally into price and volume effects.',calc,(('symmetric price effect', 'number', False), ('symmetric volume effect', 'number', False), ('total nominal expenditure change', 'number', False), ('current nominal expenditure', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
