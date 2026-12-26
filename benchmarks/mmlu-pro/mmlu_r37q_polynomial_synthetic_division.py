# SPDX-License-Identifier: Apache-2.0
"""Use Horner synthetic division and reconstruct derivative at the division root."""
from mmlu_r37q_support import *
def calc(a,x):
    if len(a)<2 or not a[-1]:raise ValueError("polynomial degree")
    q=[F(0)]*(len(a)-1);q[-1]=a[-1]
    for i in range(len(q)-2,-1,-1):q[i]=bounded(a[i+1]+x*q[i+1])
    rem=a[0]+x*q[0];der=F(0)
    for z in reversed(q):der=bounded(der*x+z)
    return tuple(q),rem,der,len(q)-1
MODELS=(model('synthetic division of an ascending polynomial by a linear root factor',{'a':vec('ascending polynomial coefficient vector'),'x':scalar('root parameter')},'polynomial_synthetic_division','Use Horner synthetic division and reconstruct derivative at the division root.',calc,(('ascending quotient coefficient vector', 'vector', False), ('division remainder', 'number', False), ('original derivative at root parameter', 'number', False), ('quotient degree', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
