# SPDX-License-Identifier: Apache-2.0
"""Integrate absolute sinusoidal output over a cycle for DC and RMS, form/ripple factor and resistive power."""
from mmlu_r34q_support import *
def calc(a,r):
    positive(a,r);avg=2*float(a)/math.pi;rms=float(a)/math.sqrt(2);form=rms/avg
    return avg,rms,form,math.sqrt(form**2-1),a*a/(2*r),a/r
MODELS=(model('ideal full wave rectified sinusoid delivered to constant resistive load without smoothing',{'a':scalar('positive sinusoidal peak voltage'),'r':scalar('constant load resistance')},'rectified_sine_moments','Integrate absolute sinusoidal output over a cycle for DC and RMS, form/ripple factor and resistive power.',calc,
(('mean rectified voltage', 'number', True), ('rms rectified voltage', 'number', True), ('form factor', 'number', True), ('ripple factor', 'number', True), ('average resistive load power', 'number', False), ('peak load current', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
