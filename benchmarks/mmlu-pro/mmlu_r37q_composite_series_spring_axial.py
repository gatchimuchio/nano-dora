# SPDX-License-Identifier: Apache-2.0
"""Add compliances, compute each extension and reversible stored energy."""
from mmlu_r37q_support import *
def calc(k,f):
    positive(*k)
    if not k:raise ValueError("spring list")
    c=sum(1/x for x in k);d=tuple(f/x for x in k)
    return 1/c,d,sum(d),f*f*c/2
MODELS=(model('multiple linear elastic springs connected in series and carrying a prescribed common load',{'k':vec('positive spring stiffness vector'),'f':scalar('signed common axial force')},'composite_series_spring_axial','Add compliances, compute each extension and reversible stored energy.',calc,(('equivalent series stiffness', 'number', False), ('spring extension vector', 'vector', False), ('total signed extension', 'number', False), ('stored total strain energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
