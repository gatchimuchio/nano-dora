# SPDX-License-Identifier: Apache-2.0
"""No-arbitrage forward ratio equates compounded domestic and currency-covered foreign terminal incomes."""
from mmlu_r34q_support import *
def calc(s,d,f,a):
    positive(s,a,1+d,1+f);forward=s*(1+d)/(1+f);foreign=a/s;term=foreign*(1+f)
    return forward,forward/s-1,foreign,term,forward*term,a*(1+d)
MODELS=(model('abstract single horizon covered interest parity with domestic units per foreign currency and matching maturity simple rates',{'s':scalar('spot domestic currency per foreign currency'),'d':rate('domestic horizon return rate'),'f':rate('foreign horizon return rate'),'a':scalar('initial domestic principal')},'covered_interest_parity','No-arbitrage forward ratio equates compounded domestic and currency-covered foreign terminal incomes.',calc,
(('parity forward domestic currency per foreign currency', 'number', False), ('forward premium relative to spot', 'number', False), ('converted initial foreign principal', 'number', False), ('terminal foreign investment amount', 'number', False), ('covered terminal domestic currency amount', 'number', False), ('domestic investment terminal amount', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
