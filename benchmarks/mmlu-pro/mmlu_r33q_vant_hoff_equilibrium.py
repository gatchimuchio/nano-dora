# SPDX-License-Identifier: Apache-2.0
"""Integrated van t Hoff equation for academic equilibrium with constant enthalpy ratio to gas constant."""
from mmlu_r33q_support import *
def calc(k,h,t,u):
    positive(k,t,u);z=h*(1/t-1/u)
    if abs(z)>50:raise ValueError("bounded exponent")
    q=math.exp(float(z));k2=float(k)*q
    return z,q,k2,1/k2,math.log(float(k))+float(z)
MODELS=(model('ideal van t hoff equilibrium constant change with constant standard reaction enthalpy over gas constant',{"k":scalar("initial equilibrium constant"),"h":scalar("standard enthalpy divided by gas constant in kelvin"),"t":scalar("initial absolute temperature"),"u":scalar("final absolute temperature")},'vant_hoff_equilibrium','Integrated van t Hoff equation for academic equilibrium with constant enthalpy ratio to gas constant.',calc,
(('natural log of equilibrium constant ratio', 'number', False), ('final to initial equilibrium constant ratio', 'number', True), ('final equilibrium constant', 'number', True), ('equilibrium constant for reverse reaction at final temperature', 'number', True), ('natural log of final equilibrium constant', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
