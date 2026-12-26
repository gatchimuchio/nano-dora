# SPDX-License-Identifier: Apache-2.0
"""Propagate surviving energy and derive per-transfer energy loss and endpoint fraction."""
from mmlu_r37q_support import *
def calc(E,p):
    nonnegative(E);probability(*p)
    if not p:raise ValueError("transfer list")
    x=E;out=[];loss=[]
    for a in p:y=bounded(x*a);out.append(y);loss.append(x-y);x=y
    return tuple(out),tuple(loss),x,finite_product(p)
MODELS=(model('successive trophic transfer with producer energy and stipulated transfer efficiencies',{'E':scalar('producer available energy'),'p':vec('ordered trophic transfer efficiency vector')},'food_chain_trophic_transfer','Propagate surviving energy and derive per-transfer energy loss and endpoint fraction.',calc,(('energy after each transfer vector', 'vector', False), ('loss per transfer vector', 'vector', False), ('final trophic energy', 'number', False), ('overall transfer fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
