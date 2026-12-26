# SPDX-License-Identifier: Apache-2.0
"""Steady adiabatic mixing energy balance determines extraction fraction and turbine work accounting per boiler mass."""
from mmlu_r34q_support import *
def calc(h1,h2,h3,h4,h5):
    if not h1>h2>h3 or not h2>h5>h4 or min(h1,h2,h3,h4,h5)<0:raise ValueError("enthalpy ordering")
    y=(h5-h4)/(h2-h4);w1=h1-h2;w2=(1-y)*(h2-h3)
    return y,1-y,w1,w2,w1+w2,h1-h5
MODELS=(model('ideal regenerative steam cycle with single open mixing feedwater heater and specified specific enthalpies',{'h1':scalar('high pressure turbine inlet enthalpy'),'h2':scalar('bleed steam enthalpy'),'h3':scalar('low pressure turbine outlet enthalpy'),'h4':scalar('feedwater heater cold inlet enthalpy'),'h5':scalar('mixed feedwater outlet enthalpy')},'open_feedwater_heater','Steady adiabatic mixing energy balance determines extraction fraction and turbine work accounting per boiler mass.',calc,
(('extracted steam fraction', 'rate', False), ('low pressure turbine mass fraction', 'rate', False), ('first stage specific turbine work', 'number', False), ('second stage work per boiler mass', 'number', False), ('total turbine work per boiler mass', 'number', False), ('enthalpy increase from mixed outlet to turbine inlet', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
