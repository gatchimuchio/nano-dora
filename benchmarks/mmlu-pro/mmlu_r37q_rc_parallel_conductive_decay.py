# SPDX-License-Identifier: Apache-2.0
"""Combine parallel conductances and obtain initial current, decay constant and total energy."""
from mmlu_r37q_support import *
def calc(r,c,v0):
    positive(*r,c)
    if not r:raise ValueError("resistance list")
    G=sum(1/x for x in r);return 1/G,c/G,v0*G,c*v0*v0/2
MODELS=(model('isolated initially charged ideal capacitor connected to multiple positive parallel discharge resistances',{'r':vec('parallel resistor vector'),'c':scalar('capacitor value'),'v0':scalar('signed initial capacitor voltage')},'rc_parallel_conductive_decay','Combine parallel conductances and obtain initial current, decay constant and total energy.',calc,(('equivalent discharge resistance', 'number', False), ('voltage exponential time constant', 'number', False), ('initial signed net discharge current', 'number', False), ('initial capacitor stored energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
