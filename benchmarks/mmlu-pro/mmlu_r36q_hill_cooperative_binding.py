# SPDX-License-Identifier: Apache-2.0
"""Compute hill saturation, odds, and log concentration derivative."""
from mmlu_r36q_support import *
def calc(s,K,n):
    positive(s,K);n=integer(n,1,20);u=bounded((s/K)**n);q=u/(1+u)
    return q,u,n*q*(1-q),n*q*(1-q)/s
MODELS=(model('equilibrium occupancy represented by ideal hill binding isotherm with positive integer hill exponent',{'s':scalar('free ligand concentration'),'K':scalar('half saturation concentration'),'n':scalar('hill exponent integer')},'hill_cooperative_binding','Compute hill saturation, odds, and log concentration derivative.',calc,
(('fractional saturation', 'rate', False), ('bound to unbound occupancy odds', 'number', False), ('saturation derivative with natural log concentration', 'number', False), ('saturation derivative with concentration', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
