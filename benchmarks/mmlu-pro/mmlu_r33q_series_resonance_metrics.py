# SPDX-License-Identifier: Apache-2.0
"""Ideal sinusoidal series RLC resonance, bandwidth and reactive magnification."""
from mmlu_r33q_support import *
def calc(r,l,c,v):
    positive(r,l,c,v);w=1/sqrt(l*c);q=w*l/r;i=v/r
    return w,q,r/l,i,q*v
MODELS=(model('sinusoidal series rlc circuit evaluated at current resonance',{"r":scalar("resistance in ohms"),"l":scalar("inductance in henries"),"c":scalar("capacitance in farads"),"v":scalar("source rms voltage in volts")},'series_resonance_metrics','Ideal sinusoidal series RLC resonance, bandwidth and reactive magnification.',calc,
(('resonant angular frequency in radians per second', 'number', False), ('quality factor', 'number', False), ('half power angular bandwidth in radians per second', 'number', False), ('resonant rms current in amperes', 'number', False), ('resonant capacitor rms voltage in volts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
