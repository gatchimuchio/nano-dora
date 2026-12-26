# SPDX-License-Identifier: Apache-2.0
"""Simultaneous reciprocal service accounting equations; remaining fraction of each total service cost is allocated to operations."""
from mmlu_r34q_support import *
def calc(a,b,x,y):
    nonnegative(a,b);probability(x,y);d=1-x*y;positive(d)
    A=(a+y*b)/d;B=b+x*A;P=(1-x)*A;Q=(1-y)*B
    return A,B,x*A,y*B,P,Q,P+Q
MODELS=(model('two reciprocal service departments with specified cross use fractions and one final operating destination',{'a':scalar('first service direct cost'),'b':scalar('second service direct cost'),'x':rate('first service delivered to second fraction'),'y':rate('second service delivered to first fraction')},'reciprocal_service_department_cost','Simultaneous reciprocal service accounting equations; remaining fraction of each total service cost is allocated to operations.',calc,
(('first reciprocal total service cost', 'number', False), ('second reciprocal total service cost', 'number', False), ('first to second reciprocal assigned cost', 'number', False), ('second to first reciprocal assigned cost', 'number', False), ('first service allocated to operating destination', 'number', False), ('second service allocated to operating destination', 'number', False), ('total operating destination allocation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
