# SPDX-License-Identifier: Apache-2.0
"""Repeated binary doubling determines population, cumulative new cells, and total division events."""
from mmlu_r35q_support import *
def calc(N,t,d):
    N=integer(N,1,1000000);d=integer(d,1,30);positive(t);n=N*2**d
    return n,n-N,N*2**(d-1),t*d,F(n,N)
MODELS=(model('ideal synchronous binary cell division without death and with fixed generation period',{'N':scalar('initial cell count'),'t':scalar('generation period abstract time units'),'d':scalar('number of completed generations')},'synchronous_binary_cell_division','Repeated binary doubling determines population, cumulative new cells, and total division events.',calc,
(('cell count after given generations', 'number', False), ('total binary division events', 'number', False), ('division events in last generation', 'number', False), ('total elapsed abstract time units', 'number', False), ('fold population increase', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
