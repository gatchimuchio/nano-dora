# SPDX-License-Identifier: Apache-2.0
"""Balanced lagging three phase load powers using signed two-wattmeter convention."""
from mmlu_r33q_support import *
def calc(a,b):
    p=a+b;positive(p)
    if a<b:raise ValueError("lagging convention")
    q=sqrt(F(3))*(a-b);s=sqrt(p*p+q*q)
    return p,q,s,p/s,q/p
MODELS=(model('balanced lagging three phase load using two wattmeters with reactive power sqrt three times first minus second',{"a":scalar("first wattmeter reading in watts"),"b":scalar("second wattmeter reading in watts")},'two_wattmeter_method','Balanced lagging three phase load powers using signed two-wattmeter convention.',calc,
(('active power in watts', 'number', False), ('reactive power in vars', 'number', True), ('apparent power in volt amperes', 'number', True), ('power factor', 'number', True), ('tangent of lagging phase angle', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
