# SPDX-License-Identifier: Apache-2.0
"""Compute ambiguity-free maximum window and ideal no-loss cycle utilization including data serialization."""
from mmlu_r36q_support import *
def calc(b,w,d,p,a):
    b=integer(b,1,30);w=integer(w,1,2**(b-1));positive(d);nonnegative(p,a)
    if a>d:raise ValueError("ack serialization must not be limiting")
    cycle=d+2*p+a
    return 2**b,2**(b-1),min(F(1),w*d/cycle),cycle
MODELS=(model('ideal full duplex lossless selective repeat arq with equal sender receiver window and power of two sequence number modulus',{'b':scalar('sequence number bit count'),'w':scalar('chosen frame window count'),'d':scalar('data frame transmit duration'),'p':scalar('one way propagation duration'),'a':scalar('ack transmit duration')},'selective_repeat_window_constraint','Compute ambiguity-free maximum window and ideal no-loss cycle utilization including data serialization.',calc,
(('sequence space size', 'number', False), ('maximum safe equal window size', 'number', False), ('ideal sender data transmission utilization', 'rate', False), ('first acknowledgement return duration', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
