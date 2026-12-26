# SPDX-License-Identifier: Apache-2.0
"""Virtual-ground current balance gives weighted negative sum and resistive dissipation."""
from mmlu_r34q_support import *
def calc(v,r,f):
    matching(v,r);positive(f,*r);i=tuple(a/b for a,b in zip(v,r));s=sum(i);y=-f*s
    return i,s,y,tuple(-f/x for x in r),y*y/f,sum(a*a/b for a,b in zip(v,r))
MODELS=(model('ideal linear unsaturated inverting operational amplifier summer with grounded noninverting input',{'v':vec('input voltages in order'),'r':vec('corresponding input resistances'),'f':scalar('feedback resistance')},'inverting_summer_ideal','Virtual-ground current balance gives weighted negative sum and resistive dissipation.',calc,
(('input resistor current vector toward virtual ground', 'vector', False), ('summed input current toward virtual ground', 'number', False), ('output voltage', 'number', False), ('signed per input voltage gain vector', 'vector', False), ('feedback resistor dissipation', 'number', False), ('total input resistor dissipation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
