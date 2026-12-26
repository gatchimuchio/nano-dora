# SPDX-License-Identifier: Apache-2.0
"""Separate rotational and translational energy with static friction under a no-slip assumption."""
from mmlu_r35q_support import *
def calc(m,g,s,b,d):
    positive(m,g,s,b,d)
    if s>=1:raise ValueError("nonvertical incline")
    a=g*s/(1+b);f=m*b*a;v2=2*a*d;N=m*g*sqrt(1-s*s)
    return a,f,v2,m*v2/2,m*b*v2/2,f/N
MODELS=(model('rigid symmetric body rolling without slip down constant incline from rest',{'m':scalar('body mass kilograms'),'g':scalar('gravitational acceleration metres per second squared'),'s':scalar('sine of incline angle'),'b':scalar('dimensionless moment of inertia ratio'),'d':scalar('distance travelled down incline metres')},'rolling_incline_energy','Separate rotational and translational energy with static friction under a no-slip assumption.',calc,
(('centre of mass acceleration metres per second squared', 'number', False), ('uphill static friction newtons', 'number', False), ('final centre of mass speed squared', 'number', False), ('final translational kinetic energy joules', 'number', False), ('final rotational kinetic energy joules', 'number', False), ('minimum static friction coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
