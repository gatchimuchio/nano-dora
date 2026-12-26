# SPDX-License-Identifier: Apache-2.0
"""Kirchhoff current law determines the common terminal voltage and each signed source current."""
from mmlu_r35q_support import *
def calc(a,b,r,s,R):
    positive(a,b,r,s,R);V=(a/r+b/s)/(1/r+1/s+1/R);i=(a-V)/r;j=(b-V)/s
    return V,i,j,V/R,V*V/R,i*i*r+j*j*s
MODELS=(model('parallel direct current sources with equal polarity internal resistances and a resistive load',{'a':scalar('first source emf volts'),'b':scalar('second source emf volts'),'r':scalar('first source internal resistance ohms'),'s':scalar('second source internal resistance ohms'),'R':scalar('load resistance ohms')},'parallel_emf_sources','Kirchhoff current law determines the common terminal voltage and each signed source current.',calc,
(('load terminal voltage volts', 'number', False), ('first source supplied current amperes', 'number', False), ('second source supplied current amperes', 'number', False), ('resistive load current amperes', 'number', False), ('load power watts', 'number', False), ('total internal dissipation watts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
