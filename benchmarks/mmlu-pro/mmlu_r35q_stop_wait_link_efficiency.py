# SPDX-License-Identifier: Apache-2.0
"""Compute exact link utilization and payload throughput with explicit acknowledgement serialization."""
from mmlu_r35q_support import *
def calc(L,R,d,A,P):
    positive(L,R,A,P);nonnegative(d)
    if P>L:raise ValueError("payload cannot exceed frame")
    t=L/R;a=A/R;c=t+a+2*d
    return t,a,c,t/c,P/c
MODELS=(model('stop and wait error free data link with separate fixed propagation and transmission times',{'L':scalar('data frame bits'),'R':scalar('link bit rate per second'),'d':scalar('one way propagation seconds'),'A':scalar('acknowledgement bits'),'P':scalar('payload bits per data frame')},'stop_wait_link_efficiency','Compute exact link utilization and payload throughput with explicit acknowledgement serialization.',calc,
(('frame serialization seconds', 'number', False), ('acknowledgement serialization seconds', 'number', False), ('stop and wait cycle seconds', 'number', False), ('forward data transmission utilization', 'rate', False), ('payload throughput bits per second', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
