# SPDX-License-Identifier: Apache-2.0
"""Backward induction over wholesale and retail prices; compare vertically integrated monopoly."""
from mmlu_r34q_support import *
def calc(a,b,u,d):
    positive(a,b);nonnegative(u,d);m=a-u-d;positive(m)
    w=(a-d+u)/2;q=(a-d-w)/(2*b);p=a-b*q
    r=(p-w-d)*q;s=(w-u)*q;qi=m/(2*b);pi=a-b*qi
    return w,p,q,s,r,r+s,qi,pi,(pi-u-d)*qi
MODELS=(model('two stage vertical monopoly with linear inverse consumer demand and constant marginal costs at each stage',{'a':scalar('inverse demand intercept'),'b':scalar('positive inverse demand slope coefficient'),'u':scalar('upstream marginal cost'),'d':scalar('downstream nonwholesale marginal cost')},'vertical_double_marginalization','Backward induction over wholesale and retail prices; compare vertically integrated monopoly.',calc,
(('equilibrium wholesale price', 'number', False), ('equilibrium final consumer price', 'number', False), ('equilibrium decentralized sales volume', 'number', False), ('upstream operating profit', 'number', False), ('downstream operating profit', 'number', False), ('total decentralized operating profit', 'number', False), ('integrated monopoly sales volume', 'number', False), ('integrated monopoly final price', 'number', False), ('integrated monopoly operating profit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
