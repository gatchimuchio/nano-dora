# SPDX-License-Identifier: Apache-2.0
"""Sort willingness descending and costs ascending, trade all strictly positive surplus pairs."""
from mmlu_r37q_support import *
def calc(b,s0):
    nonnegative(*b,*s0)
    if not b or not s0:raise ValueError("empty side")
    bs=sorted(b,reverse=True);ss=sorted(s0);k=sum(x>y for x,y in zip(bs,ss))
    return k,sum(bs[:k])-sum(ss[:k]),sum(bs[:k]),sum(ss[:k])
MODELS=(model('unit quantity buyer willingness and seller reserve costs in competitive surplus maximization',{'b':vec('buyer willingness to pay vector'),'s0':vec('seller reservation cost vector')},'abstract_market_double_auction','Sort willingness descending and costs ascending, trade all strictly positive surplus pairs.',calc,(('strictly positive surplus trade count', 'number', False), ('maximal aggregate positive gains from trade', 'number', False), ('total willingness of matched buyers', 'number', False), ('total reservation cost of matched sellers', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
