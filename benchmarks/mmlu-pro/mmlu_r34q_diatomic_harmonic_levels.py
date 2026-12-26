# SPDX-License-Identifier: Apache-2.0
"""Reduced mass, harmonic angular frequency, period and quantum oscillator energy levels."""
from mmlu_r34q_support import *
def calc(a,b,k,h,n):
    positive(a,b,k,h);n=integer(n,0,10**6);m=a*b/(a+b);w=sqrt(k/m)
    return m,w,2*math.pi/float(w),h*w,h*w/2,h*w*(n+F(1,2))
MODELS=(model('ideal harmonic diatomic oscillator in consistent units with supplied reduced planck constant',{'a':scalar('first atom mass'),'b':scalar('second atom mass'),'k':scalar('harmonic force constant'),'h':scalar('reduced planck constant'),'n':scalar('vibrational quantum number')},'diatomic_harmonic_levels','Reduced mass, harmonic angular frequency, period and quantum oscillator energy levels.',calc,
(('reduced mass', 'number', False), ('harmonic angular frequency', 'number', True), ('classical oscillation period', 'number', True), ('adjacent quantum level energy spacing', 'number', True), ('ground state energy', 'number', True), ('specified vibrational level energy', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
