# SPDX-License-Identifier: Apache-2.0
"""Use base identity currency plus reserves and money stock currency plus deposits."""
from mmlu_r37q_support import *
def calc(c,r0,e,B):
    nonnegative(c,r0,e,B);positive(c+r0+e)
    if r0+e>1:raise ValueError("reserve fraction")
    D=B/(c+r0+e);C=c*D
    return D,C,D+C,(1+c)/(c+r0+e)
MODELS=(model('stylized banking system with fixed currency and reserve ratios relative to bank deposits',{'c':scalar('public currency to deposits ratio'),'r0':scalar('required reserve to deposits ratio'),'e':scalar('excess reserve to deposits ratio'),'B':scalar('stipulated monetary base level')},'fiscal_open_market_money_multiplier','Use base identity currency plus reserves and money stock currency plus deposits.',calc,(('deposits level', 'number', False), ('currency level', 'number', False), ('broad money stock level', 'number', False), ('money multiplier', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
