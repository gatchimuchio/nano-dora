# SPDX-License-Identifier: Apache-2.0
"""Exact rational continued fractions and convergents."""
from mmlu_r32q_support import *
def calc(a):
    a=ints(a,-10000,10000)
    if len(a)>64 or any(x<1 for x in a[1:]):raise ValueError("regular continued fraction")
    p0,p1,q0,q1=0,1,1,0
    for x in a:p0,p1,q0,q1=p1,x*p1+p0,q1,x*q1+q0
    return F(p1,q1),p1,q1,(p0,q0),abs(p1*q0-p0*q1)
MODELS=(model(r"regular finite continued fraction with partial quotients in order",{"a":vec("partial quotients")},"cf_convergents","Recurrence for numerator and denominator of exact convergents.",calc,(
("value","number",False),("numerator in lowest terms","number",False),("denominator in lowest terms","number",False),("previous numerator and denominator vector","vector",False),("absolute determinant of last two convergents","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
