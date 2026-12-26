# SPDX-License-Identifier: Apache-2.0
"""Use reversible entropy balance and energy conservation for both heat streams."""
from mmlu_r37q_support import *
def calc(h,c,w):
    positive(h,c,h-c);nonnegative(w);cop=c/(h-c);Qc=cop*w
    return cop,cop+1,Qc,Qc+w
MODELS=(model('reversible refrigerator between two absolute temperature reservoirs and prescribed input work',{'h':scalar('hot absolute temperature'),'c':scalar('cold absolute temperature'),'w':scalar('nonnegative work input')},'two_reservoir_carnot_refrigerator','Use reversible entropy balance and energy conservation for both heat streams.',calc,(('refrigerator coefficient of performance', 'number', False), ('heat pump coefficient of performance', 'number', False), ('heat absorbed from cold reservoir', 'number', False), ('heat rejected to hot reservoir', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
