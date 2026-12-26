# SPDX-License-Identifier: Apache-2.0
"""Guess floor adjusts response probability and item Fisher information derives from response derivative."""
from mmlu_r35q_support import *
def calc(a,b,c,t):
    positive(a);probability(c)
    if c>=1:raise ValueError("nonconstant item")
    z=float(a*(t-b));L=1/(1+math.exp(-z));p=float(c)+(1-float(c))*L;v=float(a)*(1-float(c))*L*(1-L)
    if not 0<p<1:raise ValueError("nonsaturated response")
    return p,v, v*v/(p*(1-p)),p*(1-p)
MODELS=(model('abstract logistic three parameter item response model with unit logistic scaling',{'a':scalar('item discrimination coefficient'),'b':scalar('item difficulty location'),'c':rate('item lower asymptote probability'),'t':scalar('person latent ability coordinate')},'irt_three_parameter_item','Guess floor adjusts response probability and item Fisher information derives from response derivative.',calc,
(('correct response probability', 'number', True), ('derivative of correct probability with respect to ability', 'number', True), ('item fisher information', 'number', True), ('item response variance', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
