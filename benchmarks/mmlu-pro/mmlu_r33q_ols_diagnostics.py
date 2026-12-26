# SPDX-License-Identifier: Apache-2.0
"""Full column rank ordinary least squares from an explicit design matrix."""
from mmlu_r33q_support import *
def calc(x,y):
    scalar_grid(x);n,p=len(x),len(x[0])
    if n<=p or len(y)!=n or n>30 or p>8:raise ValueError("residual degrees")
    xt=transpose(x);beta=solve_linear(matmul(xt,x),tuple(dot(c,y) for c in xt))
    fitted=tuple(dot(r,beta) for r in x);res=tuple(u-v for u,v in zip(y,fitted));sse=sum(e*e for e in res)
    if any(r[0]!=1 for r in x):raise ValueError("intercept first")
    tss=sumsq(y);positive(tss)
    return beta,fitted,sse,1-sse/tss,n-p
MODELS=(model('full rank ordinary least squares regression with first design column an intercept',{"x":mat("design matrix"),"y":vec("response vector")},'ols_diagnostics','Full column rank ordinary least squares from an explicit design matrix.',calc,
(('coefficient vector', 'vector', False), ('fitted response vector', 'vector', False), ('residual sum of squares', 'number', False), ('coefficient of determination', 'number', False), ('residual degrees of freedom', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
