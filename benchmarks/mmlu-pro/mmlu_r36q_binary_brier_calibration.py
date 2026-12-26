# SPDX-License-Identifier: Apache-2.0
"""Compute mean squared probability score and aggregate calibration loss, compare base rate."""
from mmlu_r36q_support import *
def calc(p,y):
    matching(p,y);probability(*p);y=ints(y,0,1)
    u=mean(p);v=mean(y);b=mean(tuple((x-z)**2 for x,z in zip(p,y)))
    return b,u,v,u-v,v*(1-v)
MODELS=(model('binary probabilistic forecasts with paired realized outcomes',{'p':vec('predicted probability vector'),'y':vec('realized binary outcome vector')},'binary_brier_calibration','Compute mean squared probability score and aggregate calibration loss, compare base rate.',calc,
(('mean brier score', 'number', False), ('mean forecast probability', 'rate', False), ('event base rate', 'rate', False), ('mean calibration signed error', 'number', False), ('constant base rate brier score', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
