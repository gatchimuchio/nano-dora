# SPDX-License-Identifier: Apache-2.0
"""Multiply transmittances along the ray and track absorption or loss at each layer."""
from mmlu_r37q_support import *
def calc(t,I):
    probability(*t);nonnegative(I)
    if not t:raise ValueError("empty layers")
    x=I;loss=[]
    for u in t:loss.append(x*(1-u));x=bounded(x*u)
    return x,tuple(loss),sum(loss),finite_product(t)
MODELS=(model('independent attenuating layers with stipulated per layer transmittances and incident beam intensity',{'t':vec('individual transmittance fraction vector'),'I':scalar('incident scalar intensity')},'first_order_spatial_attenuation_discrete_layers','Multiply transmittances along the ray and track absorption or loss at each layer.',calc,(('final transmitted intensity', 'number', False), ('intensity lost in each layer vector', 'vector', False), ('total lost intensity', 'number', False), ('overall transmittance fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
