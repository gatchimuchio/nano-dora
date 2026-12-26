# SPDX-License-Identifier: Apache-2.0
"""Compute consecutive Legendre polynomials and derivative from a stable recurrence."""
from mmlu_r35q_support import *
def calc(n,x):
    n=integer(n,1,100)
    if not -1<x<1:raise ValueError("interior of orthogonality interval")
    a,b=F(1),x
    for k in range(1,n):a,b=b,bounded(((2*k+1)*x*b-k*a)/(k+1))
    c=((2*n+1)*x*b-n*a)/(n+1)
    d=n*(a-x*b)/(1-x*x)
    return b,a,c,d,F(2,2*n+1)
MODELS=(model('legendre polynomial evaluated by three term recurrence at finite real coordinate',{'n':scalar('polynomial degree'),'x':scalar('evaluation coordinate')},'legendre_recurrence','Compute consecutive Legendre polynomials and derivative from a stable recurrence.',calc,
(('degree n polynomial value', 'number', False), ('previous degree polynomial value', 'number', False), ('next degree polynomial value', 'number', False), ('degree n derivative', 'number', False), ('squared integral norm over minus one to one', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
