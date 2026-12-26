# SPDX-License-Identifier: Apache-2.0
"""Power-law adsorption loading, marginal derivative, and scaling response within the declared empirical model."""
from mmlu_r34q_support import *
def calc(k,a,c,s):
    positive(k,a,c,s)
    if a>5:raise ValueError("power model exponent budget")
    q=float(k)*float(c)**float(a);ratio=float(s)**float(a)
    return q,q*float(a/c),ratio,q*ratio,a
MODELS=(model('empirical freundlich equilibrium loading with explicit positive power exponent',{'k':scalar('freundlich coefficient'),'a':scalar('power exponent'),'c':scalar('reference concentration'),'s':scalar('positive concentration multiplier')},'freundlich_power_isotherm','Power-law adsorption loading, marginal derivative, and scaling response within the declared empirical model.',calc,
(('reference equilibrium loading', 'number', True), ('local loading concentration derivative', 'number', True), ('loading multiplier at changed concentration', 'number', True), ('loading at changed concentration', 'number', True), ('log loading versus log concentration slope', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
