# SPDX-License-Identifier: Apache-2.0
"""Exact rational univariate polynomial arithmetic, coefficients low to high."""
from mmlu_r31q_support import *

def norm(a):
    a=list(a)
    if len(a)>40:raise ValueError("degree budget")
    while len(a)>1 and not a[-1]:a.pop()
    return tuple(a)

def divide(a,b):
    a,b=norm(a),norm(b)
    if not any(b):raise ValueError("division by zero polynomial")
    r=list(a);q=[F(0)]*max(1,len(a)-len(b)+1)
    while len(r)>=len(b) and any(r):
        j=len(r)-len(b);c=bounded(r[-1]/b[-1]);q[j]=c
        for i,v in enumerate(b):r[j+i]=bounded(r[j+i]-c*v)
        r=list(norm(r))
    return norm(q),norm(r)

def gcd(a,b):
    a,b=norm(a),norm(b)
    if not any(a) and not any(b):raise ValueError("undefined gcd")
    while any(b):a,b=b,divide(a,b)[1]
    return tuple(x/a[-1] for x in a)

def derivative(a):
    a=norm(a);return norm(tuple(i*a[i] for i in range(1,len(a))) or (F(0),))

def squarefree(a,mode):
    a=norm(a)
    if not any(a):raise ValueError("zero polynomial")
    d=gcd(a,derivative(a))
    return "yes" if len(d)==1 else "no"

MODELS=(
 Model(r"polynomial euclidean division with ascending coefficient order|rational polynomial long division with coefficients in ascending degree order",{"a":vec("dividend coefficients|dividend"),"b":vec("divisor coefficients|divisor")},{
 r"quotient coefficients|quotient":out("poly_quotient","exact leading-term cancellation in Q[x]",lambda a,b:divide(a,b)[0],"vector"),
 r"remainder coefficients|remainder":out("poly_remainder","exact remainder after leading-term polynomial division",lambda a,b:divide(a,b)[1],"vector"),
 r"monic polynomial gcd coefficients|monic greatest common divisor":out("poly_gcd","iterate polynomial remainder sequence and normalize leading coefficient",gcd,"vector")}),
 Model(r"rational polynomial with ascending coefficients",{"a":vec("coefficients|polynomial coefficients")},{
 r"whether the polynomial is square-free":out("poly_squarefree","gcd(p,p') has degree zero iff p has no repeated root",lambda a:squarefree(a,"test"),"label"),
 r"square-free part coefficients":out("poly_squarefree_part","divide polynomial by gcd(p,p')",lambda a:divide(norm(a),gcd(norm(a),derivative(a)))[0],"vector")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
