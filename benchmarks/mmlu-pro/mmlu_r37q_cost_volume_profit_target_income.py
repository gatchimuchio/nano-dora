# SPDX-License-Identifier: Apache-2.0
"""Convert target after-tax income to pretax contribution required and round units up."""
from mmlu_r37q_support import *
def calc(p,v0,F0,T,t):
    positive(p,p-v0);nonnegative(v0,F0,T);probability(t);positive(1-t);c=p-v0;pt=T/(1-t);u=(F0+pt)/c
    return c,pt,u,math.ceil(u)
MODELS=(model('single product constant unit contribution and fixed costs with stipulated target after tax income',{'p':scalar('unit sale price'),'v0':scalar('unit variable cost'),'F0':scalar('fixed cost amount'),'T':scalar('target after tax profit'),'t':scalar('flat tax fraction on positive profit')},'cost_volume_profit_target_income','Convert target after-tax income to pretax contribution required and round units up.',calc,(('unit contribution margin', 'number', False), ('required pretax income', 'number', False), ('required continuous sales volume', 'number', False), ('minimum whole sales units', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
