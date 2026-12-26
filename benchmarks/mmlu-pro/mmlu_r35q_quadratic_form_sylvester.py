# SPDX-License-Identifier: Apache-2.0
"""Classify a symmetric quadratic form by determinant and leading diagonal signs."""
from mmlu_r35q_support import *
def calc(A,x):
    sym_matrix(A)
    if len(A)!=2 or len(x)!=2:raise ValueError("two dimensional form")
    a,b=A[0];c=A[1][1];d=a*c-b*b;t=a+c
    if d<0:kind="indefinite"
    elif d>0:kind="positive definite" if a>0 else "negative definite"
    elif t>0:kind="positive semidefinite singular"
    elif t<0:kind="negative semidefinite singular"
    else:kind="zero form"
    return a,d,t,dot(x,tuple(dot(r,x) for r in A)),kind
MODELS=(model('real symmetric two by two quadratic form via sylvester minor classification',{'A':mat('symmetric coefficient matrix'),'x':vec('evaluation vector')},'quadratic_form_sylvester','Classify a symmetric quadratic form by determinant and leading diagonal signs.',calc,
(('first leading principal minor', 'number', False), ('second leading principal minor', 'number', False), ('matrix trace', 'number', False), ('quadratic form value', 'number', False), ('quadratic form classification', 'label', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
