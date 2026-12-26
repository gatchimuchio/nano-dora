# SPDX-License-Identifier: Apache-2.0
"""Dark oxygen depletion estimates respiration, light net oxygen change adds to respiration for gross productivity."""
from mmlu_r35q_support import *
def calc(I,L,D,t):
    positive(I,t);nonnegative(L,D)
    if D>I or L<D or L==D:raise ValueError("valid respiration and positive gross production")
    r=(I-D)/t;n=(L-I)/t;G=n+r
    return r,n,G,r/G,n/G
MODELS=(model('theoretical paired light dark ecological chambers with equal initial dissolved oxygen and constant net rates',{'I':scalar('initial oxygen concentration units'),'L':scalar('final light oxygen concentration units'),'D':scalar('final dark oxygen concentration units'),'t':scalar('common incubation duration hours')},'light_dark_productivity','Dark oxygen depletion estimates respiration, light net oxygen change adds to respiration for gross productivity.',calc,
(('respiration concentration units per hour', 'number', False), ('net light production concentration units per hour', 'number', False), ('gross photosynthetic production concentration units per hour', 'number', False), ('respiration share of gross production', 'rate', False), ('net production share of gross production', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
