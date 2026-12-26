# SPDX-License-Identifier: Apache-2.0
"""Propagate expected generation counts without inferring clinical outcomes or intervention recommendations."""
from mmlu_r37q_support import *
def calc(I,R,n0):
    nonnegative(I,R);k=integer(n0,1,100);x=I;total=I;prev=I
    for _ in range(k):prev=x;x=bounded(x*R);total+=x
    return x,prev,total,x-I
MODELS=(model('abstract branching incidence process with constant reproduction factor and generation interval in discrete nonoverlapping generations',{'I':scalar('initial incident count expectation'),'R':scalar('nonnegative reproduction multiplier'),'n0':scalar('positive generation count')},'abstract_epidemic_serial_generation','Propagate expected generation counts without inferring clinical outcomes or intervention recommendations.',calc,(('expected final generation incidence', 'number', False), ('expected penultimate generation incidence', 'number', False), ('cumulative incidence expectation including initial', 'number', False), ('final minus initial incidence expectation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
