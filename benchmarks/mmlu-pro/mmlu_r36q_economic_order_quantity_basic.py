# SPDX-License-Identifier: Apache-2.0
"""Minimize ordering and average inventory carrying costs with explicit annual demand."""
from mmlu_r36q_support import *
def calc(D,S,h):
    positive(D,S,h);q=sqrt(2*D*S/h);a=D*S/q;b=h*q/2
    return q,D/q,a,b,a+b
MODELS=(model('deterministic steady demand economic order quantity model instantaneous replenishment no shortages',{'D':scalar('annual demand units'),'S':cash('fixed order cost'),'h':cash('annual carrying cost per unit')},'economic_order_quantity_basic','Minimize ordering and average inventory carrying costs with explicit annual demand.',calc,
(('continuous optimal order quantity units', 'number', True), ('annual order count at optimum', 'number', True), ('annual ordering cost at optimum', 'number', True), ('annual inventory carrying cost at optimum', 'number', True), ('minimum annual combined ordering carrying cost', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
