# SPDX-License-Identifier: Apache-2.0
"""Jacobi, Gauss-Seidel and power iteration with exact finite steps."""
from mmlu_r31q_support import *
def iterate(a,b,x,k,mode):
    n=len(a);k=integer(k,1,80)
    if n!=len(a[0]) or len(b)!=n or len(x)!=n or not all(a[i][i] for i in range(n)):raise ValueError("dimension or diagonal")
    x=list(x)
    for _ in range(k):
        old=x[:]
        for i,row in enumerate(a):
            prev=old if mode=="jacobi" else x
            x[i]=bounded((b[i]-sum(row[j]*prev[j] for j in range(n) if i!=j))/row[i])
    return tuple(x)
def power(a,x,k,mode):
    n=len(a);k=integer(k,1,80)
    if n!=len(a[0]) or len(x)!=n or not any(x):raise ValueError("matrix vector shape")
    for _ in range(k):
        y=tuple(dot(row,x) for row in a);scale=max(map(abs,y))
        if not scale:raise ValueError("zero iteration")
        x=tuple(bounded(v/scale) for v in y)
    if mode=="vector":return x
    return dot(x,tuple(dot(row,x) for row in a))/dot(x,x)
MODELS=(
 Model(r"jacobi linear system iterations using simultaneous updates",{"a":mat("coefficient matrix"),"b":vec("right-hand side vector"),"x":vec("initial vector"),"k":scalar("iterations|iteration count")},{
 r"iterated vector|resulting vector":out("jacobi_iterates","apply simultaneous Jacobi updates from the previous complete vector",lambda **v:iterate(**v,mode="jacobi"),"vector")}),
 Model(r"gauss-seidel linear system iterations using ascending row order",{"a":mat("coefficient matrix"),"b":vec("right-hand side vector"),"x":vec("initial vector"),"k":scalar("iterations|iteration count")},{
 r"iterated vector|resulting vector":out("gauss_seidel_iterates","update each row using most recently computed coordinates",lambda **v:iterate(**v,mode="seidel"),"vector")}),
 Model(r"power iteration with infinity-norm normalization at each step",{"a":mat("square matrix|iteration matrix"),"x":vec("initial vector"),"k":scalar("iterations|iteration count")},{
 r"normalized iterated vector":out("power_iterate","repeated matrix multiplication and division by maximum absolute coordinate",lambda **v:power(**v,mode="vector"),"vector"),
 r"rayleigh quotient of final vector":out("power_rayleigh","evaluate final vector Rayleigh quotient after power iteration",lambda **v:power(**v,mode="rayleigh"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
