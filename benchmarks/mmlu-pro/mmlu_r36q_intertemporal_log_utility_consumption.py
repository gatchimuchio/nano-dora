# SPDX-License-Identifier: Apache-2.0
"""Use lifetime budget and Euler condition to solve interior consumption and saving."""
from mmlu_r36q_support import *
def calc(y,z,R,b):
    nonnegative(y,z);positive(R,b);W=y+z/R;positive(W);c=W/(1+b);d=b*R*c
    return W,c,d,y-c,b*R
MODELS=(model('two period consumer maximizing current log consumption plus discounted future log consumption with unrestricted borrowing saving',{'y':scalar('current income'),'z':scalar('future income'),'R':scalar('positive gross intertemporal interest factor'),'b':scalar('positive future log utility weight')},'intertemporal_log_utility_consumption','Use lifetime budget and Euler condition to solve interior consumption and saving.',calc,
(('present value lifetime income', 'number', False), ('optimal current consumption', 'number', False), ('optimal future consumption', 'number', False), ('current optimal saving', 'number', False), ('optimal future to current consumption ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
