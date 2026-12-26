# SPDX-License-Identifier: Apache-2.0
"""Counting independent fair dice totals with bounded generating coefficients."""
from mmlu_r32q_support import *
def dice(n,s,t):
    n=integer(n,1,100);s=integer(s,2,100);t=integer(t,0,n*s)
    if n*s>3000:raise ValueError("dice budget")
    d=[1]
    for _ in range(n):
        # sum(k previous coefficients) via sliding window
        nxt=[0]*(len(d)+s)
        acc=0
        for z in range(1,len(nxt)):
            if z-1<len(d):acc+=d[z-1]
            if z-s-1>=0:acc-=d[z-s-1]
            nxt[z]=acc
        d=nxt
    den=s**n
    return d[t],F(d[t],den),F(sum(d[t:]),den),F(n*(s+1),2),F(n*(s*s-1),12)
MODELS=(model(r"sum of independent identically distributed fair dice numbered one through s",{"n":scalar("number of dice"),"s":scalar("sides per die"),"t":scalar("target sum")},"dice_sum","Convolution counts exact total and tail events over equally likely outcomes.",dice,(
("number of ordered outcomes equal to target","number",False),("probability of exactly target","rate",False),("probability of at least target","rate",False),("mean sum","number",False),("variance of sum","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
