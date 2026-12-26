# SPDX-License-Identifier: Apache-2.0
"""Open Leontief input-output balance and value-added accounting."""
from mmlu_r32q_support import *
def io(A,d):
    square(A);n=len(A)
    if len(d)!=n:raise ValueError("sector dimension")
    nonnegative(*d)
    for r in A:nonnegative(*r)
    col=tuple(sum(r[j] for r in A) for j in range(n))
    if any(x>=1 for x in col):raise ValueError("positive value added and productive system required")
    B=tuple(tuple(int(i==j)-x for j,x in enumerate(r)) for i,r in enumerate(A))
    x=solve_linear(B,d);nonnegative(*x)
    interm=tuple(dot(r,x) for r in A)
    va=tuple((1-s)*u for s,u in zip(col,x))
    return x,interm,va,sum(x),sum(va)
MODELS=(model(r"open leontief economy with input coefficient matrix rows as supplying sectors and columns as purchasing sectors",{"A":mat("technical coefficient matrix"),"d":vec("final demand vector")},"leontief_balance","Gross output satisfies x = A x + final demand; value added is column residual times output.",io,(
("gross output vector","vector",False),("intermediate demand vector","vector",False),("value added vector","vector",False),("total gross output","number",False),("total value added","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
