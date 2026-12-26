# SPDX-License-Identifier: Apache-2.0
"""Choose expenditure-minimizing fixed-proportion bundle at constrained positive budget and prices."""
from mmlu_r36q_support import *
def calc(a,b,p,q,I):
    positive(a,b,p,q,I);c=a*p+b*q;u=I/c
    return u,a*u,b*u,c,p*a/c
MODELS=(model('consumer with utility minimum of first and second quantities divided by fixed positive requirements',{'a':scalar('first good required units per utility unit'),'b':scalar('second good required units per utility unit'),'p':scalar('first good price'),'q':scalar('second good price'),'I':scalar('available expenditure budget')},'leontief_perfect_complements_consumer','Choose expenditure-minimizing fixed-proportion bundle at constrained positive budget and prices.',calc,
(('maximum attainable utility units', 'number', False), ('optimal first good quantity', 'number', False), ('optimal second good quantity', 'number', False), ('expenditure per utility unit', 'number', False), ('first good expenditure share', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
