# SPDX-License-Identifier: Apache-2.0
"""Forgone early-payment discount as a period borrowing cost; annualization uses explicit simple convention."""
from mmlu_r35q_support import *
def calc(I,d,a,b,y):
    positive(I,y);probability(d);nonnegative(a,b)
    if d>=1 or b<=a or y<b-a:raise ValueError("valid two payment deadlines")
    E=I*(1-d);S=I-E;R=S/E
    return E,S,b-a,R,R*y/(b-a)
MODELS=(model('abstract supplier invoice with cash discount fraction before early deadline and full payment at later deadline',{'I':scalar('invoice face currency amount'),'d':rate('early payment discount fraction'),'a':scalar('early discount deadline days'),'b':scalar('full payment deadline days'),'y':scalar('annual day count convention')},'cash_discount_trade_credit','Forgone early-payment discount as a period borrowing cost; annualization uses explicit simple convention.',calc,
(('early payment amount', 'number', False), ('discount savings currency amount', 'number', False), ('incremental credit period days', 'number', False), ('implicit incremental period cost fraction', 'rate', False), ('simple annualized cost fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
