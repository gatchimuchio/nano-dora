# SPDX-License-Identifier: Apache-2.0
"""Discount projected dividends and terminal value under constant required return exceeding terminal growth."""
from mmlu_r35q_support import *
def calc(D,a,b,r,n):
    positive(D);probability(a,b,r);n=integer(n,1,20)
    if r<=b:raise ValueError("convergent dividend value")
    last=D*(1+a)**n;next_=last*(1+b);TV=next_/(r-b);PV=sum(D*(1+a)**i/(1+r)**i for i in range(1,n+1));pvTV=TV/(1+r)**n
    return last,next_,TV,PV,pvTV,PV+pvTV
MODELS=(model('abstract two stage constant dividend growth valuation with finite first stage and perpetual terminal growth',{'D':scalar('last dividend currency amount'),'a':rate('first stage annual dividend growth fraction'),'b':rate('terminal annual dividend growth fraction'),'r':rate('annual valuation discount fraction'),'n':scalar('first stage years count')},'two_stage_dividend_value','Discount projected dividends and terminal value under constant required return exceeding terminal growth.',calc,
(('last first stage dividend', 'number', False), ('first perpetual stage dividend', 'number', False), ('terminal value at growth transition', 'number', False), ('present value of finite first stage dividends', 'number', False), ('present value of terminal value', 'number', False), ('total model present value', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
