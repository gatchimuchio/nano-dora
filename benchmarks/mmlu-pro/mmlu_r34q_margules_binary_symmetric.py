# SPDX-License-Identifier: Apache-2.0
"""Excess Gibbs energy and activity coefficients from single symmetric Margules parameter."""
from mmlu_r34q_support import *
def calc(A,x):
    probability(x)
    if abs(A)>100:raise ValueError("parameter budget")
    y=1-x;u=A*y*y;v=A*x*x
    return u,v,math.exp(float(u)),math.exp(float(v)),A*x*y,x*math.exp(float(u))
MODELS=(model('binary liquid one parameter symmetric margules activity coefficient model',{'A':scalar('dimensionless margules parameter'),'x':rate('first liquid mole fraction')},'margules_binary_symmetric','Excess Gibbs energy and activity coefficients from single symmetric Margules parameter.',calc,
(('first natural log activity coefficient', 'number', False), ('second natural log activity coefficient', 'number', False), ('first activity coefficient', 'number', True), ('second activity coefficient', 'number', True), ('excess gibbs energy divided by rt', 'number', False), ('first component activity', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
