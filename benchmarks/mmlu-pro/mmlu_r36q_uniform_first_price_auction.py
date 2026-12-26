# SPDX-License-Identifier: Apache-2.0
"""Compute monotone equilibrium bid, expected revenue, expected winning valuation and surplus."""
from mmlu_r36q_support import *
def calc(n,M,v):
    n=integer(n,2,10000);positive(M)
    if not 0<=v<=M:raise ValueError("private value support")
    win=F(n,n+1)*M;rev=F(n-1,n+1)*M
    return F(n-1,n)*v,win,rev,win-rev,(v/M)**(n-1)
MODELS=(model('symmetric risk neutral independent private values uniform on zero to positive bound first price sealed bid auction without reserve',{'n':scalar('number of bidders'),'M':scalar('common valuation distribution upper bound'),'v':scalar('designated bidder valuation')},'uniform_first_price_auction','Compute monotone equilibrium bid, expected revenue, expected winning valuation and surplus.',calc,
(('equilibrium bid at specified valuation', 'number', False), ('expected highest valuation', 'number', False), ('expected seller revenue', 'number', False), ('expected winner utility before valuations realized', 'number', False), ('conditional winning probability for designated value', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
