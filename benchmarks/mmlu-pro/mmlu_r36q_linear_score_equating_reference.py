# SPDX-License-Identifier: Apache-2.0
"""Map score from first scale into target scale by equal z score and derive slope."""
from mmlu_r36q_support import *
def calc(a,b,c,d,x):
    positive(b,d);z=(x-a)/b;k=d/b
    return z,c+z*d,k,c-k*a
MODELS=(model('linear test score equating between two forms by matching standardized score moments',{'a':scalar('source scale score mean'),'b':scalar('source scale score standard deviation'),'c':scalar('target scale score mean'),'d':scalar('target scale score standard deviation'),'x':scalar('source observed score')},'linear_score_equating_reference','Map score from first scale into target scale by equal z score and derive slope.',calc,
(('source standard score', 'number', False), ('linearly equated target score', 'number', False), ('equating slope', 'number', False), ('equating intercept', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
