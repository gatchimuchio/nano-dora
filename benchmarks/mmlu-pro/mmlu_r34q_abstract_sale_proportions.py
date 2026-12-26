# SPDX-License-Identifier: Apache-2.0
"""Subtract specified common costs and lien from proceeds then allocate residual by observed normalized ownership fractions."""
from mmlu_r34q_support import *
def calc(s,c,l,p):
    nonnegative(c,l);positive(s);total_prob(p);r=s-c-l;nonnegative(r)
    return s-c,r,tuple(x*r for x in p),c+l,F(c+l,s)
MODELS=(model('hypothetical property sale allocation with explicitly ordered sale costs and common lien followed by proportional ownership split',{'s':scalar('hypothetical sale proceeds'),'c':scalar('hypothetical common sale costs'),'l':scalar('hypothetical common lien settlement'),'p':vec('expressly specified ownership fraction vector')},'abstract_sale_proportions','Subtract specified common costs and lien from proceeds then allocate residual by observed normalized ownership fractions.',calc,
(('proceeds after common sale costs', 'number', False), ('residual after specified common deductions', 'number', False), ('owner distribution vector', 'vector', False), ('total common deductions', 'number', False), ('common deduction proportion of total sale proceeds', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
