# SPDX-License-Identifier: Apache-2.0
"""Use follower quantity best response then optimize leader quantity."""
from mmlu_r36q_support import *
def calc(a,b,c):
    positive(a,b);nonnegative(c);positive(a-c);L=(a-c)/(2*b);F0=(a-c)/(4*b);p=a-b*(L+F0)
    return L,F0,p,(p-c)*L,(p-c)*F0
MODELS=(model('linear inverse demand stackelberg quantity leader follower with identical constant marginal cost interior equilibrium',{'a':scalar('inverse demand intercept'),'b':scalar('inverse demand slope magnitude'),'c':scalar('common constant marginal cost')},'stackelberg_linear_quantity_leader','Use follower quantity best response then optimize leader quantity.',calc,
(('leader output', 'number', False), ('follower output', 'number', False), ('market price', 'number', False), ('leader profit', 'number', False), ('follower profit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
