# SPDX-License-Identifier: Apache-2.0
"""Exponential temperature excess decay and asymptotic fin heat transfer from one-dimensional steady fin theory."""
from mmlu_r35q_support import *
def calc(k,A,P,h,T,x):
    positive(k,A,P,h,T);nonnegative(x);m=sqrt(h*P/(k*A));q=k*A*m*T;d=math.exp(-float(m*x))
    return m,q,float(T)*d,float(q)*d,float(T)*(1-d)
MODELS=(model('ideal infinitely long straight constant cross section convecting fin',{'k':scalar('fin conductivity watts per metre kelvin'),'A':scalar('fin cross section square metres'),'P':scalar('wetted perimeter metres'),'h':scalar('convection coefficient watts per square metre kelvin'),'T':scalar('base temperature excess kelvins'),'x':scalar('axial distance metres')},'long_straight_fin','Exponential temperature excess decay and asymptotic fin heat transfer from one-dimensional steady fin theory.',calc,
(('fin decay coefficient per metre', 'number', False), ('base heat flow watts', 'number', False), ('local temperature excess kelvins', 'number', True), ('local axial heat flow watts', 'number', True), ('base to local temperature drop kelvins', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
