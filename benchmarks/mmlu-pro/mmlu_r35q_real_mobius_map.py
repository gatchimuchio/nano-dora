# SPDX-License-Identifier: Apache-2.0
"""Evaluate and invert a real Möbius transform and derive local derivative."""
from mmlu_r35q_support import *
def calc(a,b,c,d,x,y):
    z=a*d-b*c
    if not z or c*x+d==0 or c*y==a:raise ValueError("nondegenerate finite values")
    return (a*x+b)/(c*x+d),(b-d*y)/(c*y-a),z,z/(c*x+d)**2,-2*c*z/(c*x+d)**3
MODELS=(model('invertible real fractional linear transformation away from poles',{'a':scalar('numerator slope'),'b':scalar('numerator offset'),'c':scalar('denominator slope'),'d':scalar('denominator offset'),'x':scalar('input coordinate'),'y':scalar('specified output coordinate')},'real_mobius_map','Evaluate and invert a real Möbius transform and derive local derivative.',calc,
(('mapped coordinate', 'number', False), ('preimage of specified output', 'number', False), ('matrix determinant', 'number', False), ('first coordinate derivative', 'number', False), ('second coordinate derivative', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
