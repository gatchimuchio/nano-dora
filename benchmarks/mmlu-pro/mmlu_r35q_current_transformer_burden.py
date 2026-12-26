# SPDX-License-Identifier: Apache-2.0
"""Ampere-turn balance and ideal transformer power conservation yield secondary voltage and referred impedance."""
from mmlu_r35q_support import *
def calc(N,n,I,R):
    N=integer(N,1,100000);n=integer(n,1,100000);positive(I,R);ratio=F(N,n);i=I*ratio;v=i*R
    return ratio,i,v,i*v,R*ratio*ratio,v*ratio
MODELS=(model('ideal lossless current transformer with pure resistive secondary burden',{'N':scalar('primary winding turns'),'n':scalar('secondary winding turns'),'I':scalar('primary rms current amperes'),'R':scalar('secondary burden resistance ohms')},'current_transformer_burden','Ampere-turn balance and ideal transformer power conservation yield secondary voltage and referred impedance.',calc,
(('primary to secondary turns ratio', 'number', False), ('secondary rms current amperes', 'number', False), ('secondary burden rms voltage volts', 'number', False), ('secondary burden power watts', 'number', False), ('primary referred burden resistance ohms', 'number', False), ('primary rms voltage volts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
