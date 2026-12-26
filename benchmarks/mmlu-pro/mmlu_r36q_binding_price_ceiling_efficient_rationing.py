# SPDX-License-Identifier: Apache-2.0
"""Compute controlled quantities, surpluses, shortages, and welfare loss under declared allocation rule."""
from mmlu_r36q_support import *
def calc(a,b,c,d,p):
    positive(a,b,d,p);nonnegative(c);positive(a-c);q=(a-c)/(b+d);pe=a-b*q
    if not c<p<pe:raise ValueError("positive binding ceiling")
    s=(p-c)/d;t=(a-p)/b
    CS=(a-p)*s-b*s*s/2;PS=(p-c)*s-d*s*s/2;W=(a-c)*q-(b+d)*q*q/2
    return q,pe,s,t-s,CS,PS,W-CS-PS
MODELS=(model('linear inverse demand and upward inverse supply with binding positive price ceiling and efficient consumer rationing',{'a':scalar('demand price intercept'),'b':scalar('positive demand slope magnitude'),'c':scalar('supply price intercept'),'d':scalar('positive supply slope coefficient'),'p':scalar('fixed ceiling price')},'binding_price_ceiling_efficient_rationing','Compute controlled quantities, surpluses, shortages, and welfare loss under declared allocation rule.',calc,
(('uncontrolled equilibrium quantity', 'number', False), ('uncontrolled equilibrium price', 'number', False), ('quantity traded under ceiling', 'number', False), ('excess quantity demanded', 'number', False), ('consumer surplus efficient rationing', 'number', False), ('producer surplus', 'number', False), ('deadweight welfare loss', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
