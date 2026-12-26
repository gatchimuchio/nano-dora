# SPDX-License-Identifier: Apache-2.0
"""Generate Bezout coefficients with deterministic extended Euclid and lcm."""
from mmlu_r36q_support import *
def calc(a,b):
    a=integer(a,1,10**9);b=integer(b,1,10**9)
    r,s=a,b;x,y=1,0;u,v=0,1
    while s:
        q=r//s;r,s=s,r-q*s;x,y=y,x-q*y;u,v=v,u-q*v
    return r,x,u,a//r*b,(x,u)
MODELS=(model('extended euclidean algorithm for two strictly positive integers with standard quotient recurrence',{'a':scalar('first positive integer'),'b':scalar('second positive integer')},'euclidean_extended_bezout','Generate Bezout coefficients with deterministic extended Euclid and lcm.',calc,
(('greatest common divisor', 'number', False), ('first bezout coefficient', 'number', False), ('second bezout coefficient', 'number', False), ('least common multiple', 'number', False), ('bezout pair', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
