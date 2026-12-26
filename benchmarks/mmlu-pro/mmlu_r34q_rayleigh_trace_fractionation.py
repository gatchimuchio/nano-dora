# SPDX-License-Identifier: Apache-2.0
"""Rayleigh residual isotope ratio and integrated accumulated product ratio under constant fractionation."""
from mmlu_r34q_support import *
def calc(a,f):
    positive(a)
    if not 0<f<1 or a>20:raise ValueError("interior fraction and bounded factor")
    Ff=float(f);A=float(a);res=Ff**(A-1);cum=(1-Ff**A)/(1-Ff)
    return res,A*res,cum,Ff**A,1-Ff**A
MODELS=(model('ideal rayleigh trace isotope fractionation with constant instantaneous product to residual isotope ratio factor',{'a':scalar('instantaneous fractionation factor'),'f':rate('remaining reservoir fraction')},'rayleigh_trace_fractionation','Rayleigh residual isotope ratio and integrated accumulated product ratio under constant fractionation.',calc,
(('residual isotope ratio relative to initial', 'number', True), ('instantaneous separated product ratio relative to initial', 'number', True), ('cumulative separated product ratio relative to initial', 'number', True), ('remaining trace isotope amount fraction', 'rate', True), ('separated trace isotope amount fraction', 'rate', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
