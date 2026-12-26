# SPDX-License-Identifier: Apache-2.0
"""Academic present value and first-period lease liability amortization."""
from mmlu_r33q_support import *
def calc(p,r,n):
    positive(p);nonnegative(r);n=integer(n,2,100);v=sum(p/(1+r)**i for i in range(1,n+1));interest=r*v
    return v,interest,p-interest,v+interest-p,n*p-v
MODELS=(model('hypothetical ordinary lease with equal end of period payments and constant effective periodic discount rate',{"p":scalar("periodic payment"),"r":rate("effective periodic interest rate"),"n":scalar("number of payments")},'lease_liability_schedule','Academic present value and first-period lease liability amortization.',calc,
(('initial liability present value', 'number', False), ('first period finance charge', 'number', False), ('first period principal reduction', 'number', False), ('liability after first payment', 'number', False), ('total finance charge over lease', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
