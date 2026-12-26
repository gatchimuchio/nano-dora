# SPDX-License-Identifier: Apache-2.0
"""Equate branch divider ratios at null and calculate ideal branch currents."""
from mmlu_r37q_support import *
def calc(a,b,c,V0):
    positive(a,b,c,V0);d=b*c/a;v=V0*b/(a+b);i1=V0/(a+b);i2=V0/(c+d)
    return d,v,i1+i2,V0*(i1+i2)
MODELS=(model('ideal balanced wheatstone bridge with three resistance arms and fourth unknown resistance at null',{'a':scalar('first branch upper resistance'),'b':scalar('first branch lower resistance'),'c':scalar('second branch upper resistance'),'V0':scalar('positive supply voltage')},'ideal_wheatstone_bridge_null','Equate branch divider ratios at null and calculate ideal branch currents.',calc,(('required second branch lower resistance', 'number', False), ('common midpoint potential above lower terminal', 'number', False), ('total source current', 'number', False), ('total resistive power dissipation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
