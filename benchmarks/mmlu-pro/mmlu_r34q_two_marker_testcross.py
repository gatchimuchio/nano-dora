# SPDX-License-Identifier: Apache-2.0
"""Recombinant frequency estimate and expected class proportions under symmetric parental/recombinant classes, excluding linkage map extrapolation."""
from mmlu_r34q_support import *
def calc(c):
    c=ints(c,0,10**7)
    if len(c)!=4 or not sum(c):raise ValueError("four classified categories")
    n=sum(c);r=F(c[2]+c[3],n)
    if r>F(1,2):raise ValueError("phase classification implies invalid recombination fraction")
    p=(1-r)/2;q=r/2
    return r,1-r,(p,p,q,q),(n*p,n*p,n*q,n*q),c[2]+c[3]
MODELS=(model('ideal two marker testcross with phase classified parental and recombinant counts',{'c':vec('offspring count vector parental parental recombinant recombinant')},'two_marker_testcross','Recombinant frequency estimate and expected class proportions under symmetric parental/recombinant classes, excluding linkage map extrapolation.',calc,
(('estimated recombination fraction', 'rate', False), ('observed parental fraction', 'rate', False), ('symmetric expected category proportion vector', 'vector', False), ('symmetric expected offspring count vector', 'vector', False), ('observed recombinant count', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
