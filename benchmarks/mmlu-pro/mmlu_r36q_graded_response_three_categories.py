# SPDX-License-Identifier: Apache-2.0
"""Compute probabilities from cumulative thresholds and derive conditional score expectation."""
from mmlu_r36q_support import *
def calc(a,b,c,t):
    positive(a)
    if not b<c:raise ValueError("ordered distinct thresholds")
    def sig(x):
        z=float(x)
        if z>=0:return 1/(1+math.exp(-z))
        v=math.exp(z);return v/(1+v)
    u=sig(a*(t-b));v=sig(a*(t-c));e=u+v;var=(u+3*v)-e*e
    return 1-u,u-v,v,e,var
MODELS=(model('graded response item with three ordered response categories logistic cumulative probabilities and positive common discrimination',{'a':scalar('item discrimination'),'b':scalar('lower threshold'),'c':scalar('higher threshold'),'t':scalar('latent ability')},'graded_response_three_categories','Compute probabilities from cumulative thresholds and derive conditional score expectation.',calc,
(('lowest category probability', 'rate', True), ('middle category probability', 'rate', True), ('highest category probability', 'rate', True), ('expected category score zero one two', 'number', True), ('conditional category score variance', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
