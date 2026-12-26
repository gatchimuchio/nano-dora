# SPDX-License-Identifier: Apache-2.0
"""Ideal moist air vapor pressure and humidity ratio with explicit molar-mass ratio."""
from mmlu_r33q_support import *
def calc(p,s,r,e):
    positive(p,s,e);probability(r);positive(p-s);v=s*r
    w=e*v/(p-v);sat=e*s/(p-s)
    return v,p-v,w,sat,w/sat
MODELS=(model('ideal moist air psychrometric calculation with saturation pressure at dry bulb temperature',{"p":scalar("total pressure"),"s":scalar("saturation vapor pressure"),"r":rate("relative humidity"),"e":scalar("water vapor to dry air molar mass ratio")},'psychrometric_ratios','Ideal moist air vapor pressure and humidity ratio with explicit molar-mass ratio.',calc,
(('actual vapor partial pressure', 'number', False), ('dry air partial pressure', 'number', False), ('humidity ratio mass of water vapor per mass of dry air', 'number', False), ('saturation humidity ratio', 'number', False), ('degree of saturation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
