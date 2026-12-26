# SPDX-License-Identifier: Apache-2.0
"""Allocate positive bargaining surplus in proportion to product exponents under a fixed payoff sum."""
from mmlu_r34q_support import *
def calc(v,a,b,w):
    if not 0<w<1:raise ValueError("interior bargaining weight")
    s=v-a-b;positive(s);x=w*s;y=(1-w)*s
    return s,x,y,a+x,b+y,x/y
MODELS=(model('two party weighted nash bargaining with divisible transferable utility and fixed disagreement payoffs',{'v':scalar('total attainable payoff'),'a':scalar('first disagreement payoff'),'b':scalar('second disagreement payoff'),'w':rate('first party bargaining weight')},'weighted_nash_bargain','Allocate positive bargaining surplus in proportion to product exponents under a fixed payoff sum.',calc,
(('total surplus over disagreement', 'number', False), ('first party incremental gain', 'number', False), ('second party incremental gain', 'number', False), ('first party bargaining payoff', 'number', False), ('second party bargaining payoff', 'number', False), ('ratio of incremental gains first over second', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
