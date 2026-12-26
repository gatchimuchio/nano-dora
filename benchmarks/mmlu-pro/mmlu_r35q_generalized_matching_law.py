# SPDX-License-Identifier: Apache-2.0
"""Relative allocation ratio equals bias times reinforcement-rate ratio raised to sensitivity."""
from mmlu_r35q_support import *
def calc(r,s,b,a,N):
    positive(r,s,b,N);a=integer(a,0,5);ratio=b*(r/s)**a;p=ratio/(1+ratio)
    return ratio,p,p*N,(1-p)*N
MODELS=(model('abstract two alternative generalized matching behavior with positive reinforcement and integer sensitivity',{'r':scalar('first reinforcement rate per time'),'s':scalar('second reinforcement rate per time'),'b':scalar('bias multiplier toward first alternative'),'a':scalar('integer reinforcement sensitivity'),'N':scalar('total response count')},'generalized_matching_law','Relative allocation ratio equals bias times reinforcement-rate ratio raised to sensitivity.',calc,
(('first to second expected response ratio', 'number', False), ('first alternative expected response fraction', 'rate', False), ('first alternative expected response count', 'number', False), ('second alternative expected response count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
