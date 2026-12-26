# SPDX-License-Identifier: Apache-2.0
"""Adenylate energy charge weights ATP by one and ADP by one half; distinguish pool concentration ratios."""
from mmlu_r35q_support import *
def calc(a,d,m):
    nonnegative(a,d,m);positive(d,m);T=a+d+m
    return T,(a+d/2)/T,a/d,a/m,a/T
MODELS=(model('abstract biochemical adenylate pool with observed atp adp and amp quantities',{'a':scalar('atp amount micromoles'),'d':scalar('adp amount micromoles'),'m':scalar('amp amount micromoles')},'adenylate_energy_charge','Adenylate energy charge weights ATP by one and ADP by one half; distinguish pool concentration ratios.',calc,
(('total adenylate pool micromoles', 'number', False), ('adenylate energy charge', 'number', False), ('atp to adp amount ratio', 'number', False), ('atp to amp amount ratio', 'number', False), ('atp fraction of adenylate pool', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
