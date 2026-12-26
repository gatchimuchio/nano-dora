# SPDX-License-Identifier: Apache-2.0
"""Conserve stream heat, compute cold outlet, effectiveness, and counterflow pinch."""
from mmlu_r37q_support import *
def calc(Ch,Cc,hi,ho,ci):
    positive(Ch,Cc,hi,ho,ci)
    if not ci<=ho<=hi or not hi>ci:raise ValueError("hot stream temperature bounds")
    Q=Ch*(hi-ho);co=ci+Q/Cc
    if co>hi:raise ValueError("temperature crossing")
    return Q,co,Q/(min(Ch,Cc)*(hi-ci)),min(hi-co,ho-ci)
MODELS=(model('adiabatic counterflow sensible heat exchanger with stipulated hot outlet temperature',{'Ch':scalar('hot stream thermal capacity rate'),'Cc':scalar('cold stream thermal capacity rate'),'hi':scalar('hot inlet temperature'),'ho':scalar('hot outlet temperature'),'ci':scalar('cold inlet temperature')},'counterflow_heat_exchanger_sensible_balance','Conserve stream heat, compute cold outlet, effectiveness, and counterflow pinch.',calc,(('thermal duty', 'number', False), ('cold outlet temperature', 'number', False), ('heat exchanger effectiveness', 'rate', False), ('minimum terminal temperature difference', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
