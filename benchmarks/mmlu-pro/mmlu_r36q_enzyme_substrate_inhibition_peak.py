# SPDX-License-Identifier: Apache-2.0
"""Evaluate inhibitory rate and solve derivative zero for optimal substrate under specified phenomenological law."""
from mmlu_r36q_support import *
def calc(v,K,I,s):
    positive(v,K,I);nonnegative(s);q=sqrt(K*I);d=K+s+s*s/I
    return v*s/d,q,v*q/(K+q+q*q/I),v*(K-s*s/I)/(d*d)
MODELS=(model('hypothetical enzyme substrate inhibition described by substrate plus quadratic inhibition in michaelis denominator',{'v':scalar('positive maximum rate parameter'),'K':scalar('michaelis concentration parameter'),'I':scalar('substrate inhibition concentration parameter'),'s':scalar('substrate concentration')},'enzyme_substrate_inhibition_peak','Evaluate inhibitory rate and solve derivative zero for optimal substrate under specified phenomenological law.',calc,
(('rate at specified substrate concentration', 'number', False), ('substrate concentration of rate maximum', 'number', True), ('maximum attainable rate', 'number', True), ('local rate derivative with respect to substrate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
