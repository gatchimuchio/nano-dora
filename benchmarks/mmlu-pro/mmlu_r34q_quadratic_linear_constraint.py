# SPDX-License-Identifier: Apache-2.0
"""Stationary Lagrange multiplier with a positive diagonal quadratic and nonzero constraint."""
from mmlu_r34q_support import *
def calc(w,b,c):
    matching(w,b);positive(*w);s=sum(x*x/y for x,y in zip(b,w));positive(s)
    t=c/s;v=tuple(t*x/y for x,y in zip(b,w))
    return v,c*c/s,2*t,dot(v,b)
MODELS=(model('separable strictly convex quadratic minimization subject to one linear equality',{'w':vec('positive quadratic weights'),'b':vec('linear equality coefficient vector'),'c':scalar('equality right hand side')},'quadratic_linear_constraint','Stationary Lagrange multiplier with a positive diagonal quadratic and nonzero constraint.',calc,
(('minimizer vector', 'vector', False), ('minimum weighted sum of squares', 'number', False), ('lagrange multiplier for right hand side minus left hand side', 'number', False), ('achieved equality value', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
