# SPDX-License-Identifier: Apache-2.0
"""Characteristic invariants of a real three by three matrix."""
from mmlu_r33q_support import *
def calc(a):
    square(a)
    if len(a)!=3:raise ValueError("three by three")
    t=sum(a[i][i] for i in range(3));aa=matmul(a,a)
    q=sum(aa[i][i] for i in range(3));s=(t*t-q)/2;d=determinant(a)
    return t,s,d,(-d,s,-t,F(1)),q
MODELS=(model('three by three real matrix for characteristic polynomial invariants',{"a":mat("matrix")},'charpoly_three','Characteristic invariants of a real three by three matrix.',calc,
(('trace', 'number', False), ('sum of principal minors of order two', 'number', False), ('determinant', 'number', False), ('ascending coefficients of monic characteristic polynomial', 'vector', False), ('trace of matrix squared', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
