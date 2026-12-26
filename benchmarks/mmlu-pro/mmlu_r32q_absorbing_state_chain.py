# SPDX-License-Identifier: Apache-2.0
"""Exact fundamental matrix for finite absorbing Markov chain."""
from mmlu_r32q_support import *
def chain(Q,R,s):
    square(Q);scalar_grid(R);n=len(Q)
    if len(R)!=n:raise ValueError("transition blocks")
    for a,b in zip(Q,R):total_prob(tuple(a)+tuple(b))
    s=integer(s,1,n)-1
    Iminus=tuple(tuple(int(i==j)-x for j,x in enumerate(r)) for i,r in enumerate(Q))
    fund=tuple(zip(*(solve_linear(Iminus,tuple(F(int(k==j)) for k in range(n))) for j in range(n))))
    for r in fund:nonnegative(*r)
    B=matmul(fund,R);total_prob(B[s]);t=tuple(sum(r) for r in fund)
    return fund,B,t,t[s],B[s]
MODELS=(model(r"finite absorbing markov chain with transient-to-transient and transient-to-absorbing probability blocks",{"Q":mat("transient transition block"),"R":mat("absorbing transition block"),"s":scalar("one-based starting transient state")},"absorbing_fundamental","Solve (I-Q) inverse for expected visits and multiply by absorbing transitions.",chain,(
("fundamental matrix","matrix",False),("absorption probability matrix","matrix",False),("expected transition counts to absorption vector","vector",False),("expected transitions before absorption from start","number",False),("absorption probability vector from start","vector",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
