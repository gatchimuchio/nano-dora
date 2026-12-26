# SPDX-License-Identifier: Apache-2.0
"""Exact option position portfolio expiry profit with stated premiums."""
from mmlu_r32q_support import *
def portfolio(s,K,c,p,a,b):
    nonnegative(s,*K,*c,*p);matching(K,c,p,a,b)
    a,b=ints(a,-10000,10000),ints(b,-10000,10000)
    ivc=tuple(max(s-k,0)*n for k,n in zip(K,a))
    ivp=tuple(max(k-s,0)*n for k,n in zip(K,b))
    prem=dot(c,a)+dot(p,b)
    return sum(ivc),sum(ivp),prem,sum(ivc)+sum(ivp),sum(ivc)+sum(ivp)-prem
MODELS=(model(r"european option portfolio held to expiry with signed call and put quantities and premiums per underlying unit",{"s":scalar("terminal underlying price"),"K":vec("strike vector"),"c":vec("call premium vector"),"p":vec("put premium vector"),"a":vec("signed call quantities"),"b":vec("signed put quantities")},"option_book","Net per-position intrinsic value by sign and premium paid or received.",portfolio,(
("net call intrinsic payoff","number",False),("net put intrinsic payoff","number",False),("net initial premium paid","number",False),("total net expiry payoff","number",False),("net profit ignoring time value","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
