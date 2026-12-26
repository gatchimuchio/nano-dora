# SPDX-License-Identifier: Apache-2.0
"""Use reduced mass for relative oscillation; centre of mass constrains individual displacements."""
from mmlu_r35q_support import *
def calc(a,b,k,x):
    positive(a,b,k,x);mu=a*b/(a+b);w2=k/mu;E=k*x*x/2
    return mu,w2,b*x/(a+b),a*x/(a+b),E
MODELS=(model('two unconstrained masses joined by ideal harmonic spring with centre of mass at rest',{'a':scalar('first mass kilograms'),'b':scalar('second mass kilograms'),'k':scalar('spring constant newtons per metre'),'x':scalar('maximum spring extension metres')},'free_two_body_spring','Use reduced mass for relative oscillation; centre of mass constrains individual displacements.',calc,
(('reduced mass kilograms', 'number', False), ('relative angular frequency squared', 'number', False), ('first mass displacement amplitude metres', 'number', False), ('second mass displacement amplitude metres', 'number', False), ('total oscillation energy joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
