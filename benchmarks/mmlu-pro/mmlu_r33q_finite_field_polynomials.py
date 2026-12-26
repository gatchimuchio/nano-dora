# SPDX-License-Identifier: Apache-2.0
"""Polynomial division and evaluation over a specified prime field."""
from mmlu_r33q_support import *
def trim(a):
    a=list(a)
    while len(a)>1 and a[-1]==0:a.pop()
    return a
def divide(a,b,p):
    a,b=trim(a),trim(b)
    if not any(b):raise ValueError("zero divisor")
    q=[0]*max(1,len(a)-len(b)+1)
    while len(a)>=len(b) and any(a):
        k=len(a)-len(b);v=a[-1]*pow(b[-1],-1,p)%p;q[k]=v
        for i,z in enumerate(b):a[k+i]=(a[k+i]-v*z)%p
        a=trim(a)
    return tuple(trim(q)),tuple(a)
def calc(a,b,p,x):
    p=integer(p,2,1009)
    if any(p%i==0 for i in range(2,math.isqrt(p)+1)):raise ValueError("prime modulus")
    a,b=tuple(i%p for i in ints(a,-10**6,10**6)),tuple(i%p for i in ints(b,-10**6,10**6))
    x=integer(x,-10**6,10**6)
    if len(a)+len(b)>50:raise ValueError("degree cap")
    q,r=divide(a,b,p);u,v=a,b
    while any(v):u,v=v,divide(u,v,p)[1]
    gcd_degree=len(trim(u))-1
    return q,r,sum(z*pow(x,i,p) for i,z in enumerate(a))%p,sum(z*pow(x,i,p) for i,z in enumerate(b))%p,gcd_degree
MODELS=(model('prime finite field polynomial division with ascending coefficients',{"a":vec("dividend coefficients"),"b":vec("divisor coefficients"),"p":scalar("prime modulus"),"x":scalar("evaluation point")},'finite_field_polynomials','Polynomial division and evaluation over a specified prime field.',calc,
(('quotient coefficients', 'vector', False), ('remainder coefficients', 'vector', False), ('dividend evaluation residue', 'number', False), ('divisor evaluation residue', 'number', False), ('degree of greatest common divisor', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
