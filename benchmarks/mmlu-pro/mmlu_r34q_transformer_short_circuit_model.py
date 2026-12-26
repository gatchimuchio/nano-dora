# SPDX-License-Identifier: Apache-2.0
"""Series impedance magnitude, resistance and leakage reactance from abstract RMS short-circuit measurements."""
from mmlu_r34q_support import *
def calc(v,i,p,j):
    positive(v,i);nonnegative(p,j);z=v/i;r=p/i**2
    if r>z:raise ValueError("active power exceeds apparent")
    x=sqrt(z*z-r*r)
    return z,r,x,p/(v*i),j*j*r,j*r
MODELS=(model('idealized transformer equivalent series impedance inferred from short circuit test neglecting excitation and core loss',{'v':scalar('short circuit applied rms voltage'),'i':scalar('short circuit rms current'),'p':scalar('measured short circuit active power'),'j':scalar('comparison referred rms current')},'transformer_short_circuit_model','Series impedance magnitude, resistance and leakage reactance from abstract RMS short-circuit measurements.',calc,
(('series impedance magnitude', 'number', False), ('equivalent series resistance', 'number', False), ('equivalent leakage reactance', 'number', True), ('short circuit power factor', 'number', False), ('comparison current copper loss', 'number', False), ('comparison current resistive drop', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
