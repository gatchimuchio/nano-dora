# SPDX-License-Identifier: Apache-2.0
"""Compute choice probability, odds and comparative log odds using stable logistic evaluation."""
from mmlu_r36q_support import *
def calc(u,v,T):
    positive(T);z=(u-v)/T;t=float(z)
    p=1/(1+math.exp(-t)) if t>=0 else math.exp(t)/(1+math.exp(t))
    if not 0<p<1:raise ValueError("probabilities below numeric resolution")
    return p,1-p,math.exp(t),z
MODELS=(model('two option probabilistic choice with softmax utilities and positive common temperature',{'u':scalar('first option utility'),'v':scalar('second option utility'),'T':scalar('choice temperature')},'softmax_logit_choice_two_option','Compute choice probability, odds and comparative log odds using stable logistic evaluation.',calc,
(('first choice probability', 'rate', True), ('second choice probability', 'rate', True), ('first relative to second choice odds', 'number', True), ('first relative to second natural log odds', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
