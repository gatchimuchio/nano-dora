# SPDX-License-Identifier: Apache-2.0
"""Integrated Clausius Clapeyron equation relates log vapor pressures with reciprocal absolute temperature."""
from mmlu_r35q_support import *
def calc(P,T,U,L,R):
    positive(P,T,U,L,R);z=L/R*(1/T-1/U);s=math.exp(float(z));return z,s,s*float(P),s*float(P)-float(P)
MODELS=(model('two temperature vapor pressure with constant vaporization enthalpy ideal vapor and negligible liquid volume',{'P':scalar('reference vapor pressure pascals'),'T':scalar('reference temperature kelvin'),'U':scalar('target temperature kelvin'),'L':scalar('vaporization enthalpy joules per mole'),'R':scalar('gas constant joules per mole kelvin')},'clausius_clapeyron_vapor','Integrated Clausius Clapeyron equation relates log vapor pressures with reciprocal absolute temperature.',calc,
(('natural logarithm of final to initial vapor pressure ratio', 'number', False), ('final to initial vapor pressure ratio', 'number', True), ('target vapor pressure pascals', 'number', True), ('vapor pressure change pascals', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
