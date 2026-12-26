# SPDX-License-Identifier: Apache-2.0
"""Compound external gear train speed ratio and power transfer."""
from mmlu_r33q_support import *
def calc(a,b,e,w,t):
    matching(a,b,e);a,b=ints(a,1,10000),ints(b,1,10000);positive(w,t,*e);probability(*e)
    ratio=math.prod(F(y,x) for x,y in zip(a,b));eff=math.prod(e)
    return ratio,w/ratio,t*ratio*eff,eff,1-eff
MODELS=(model('compound gear train with successive driver driven tooth pairs and stage efficiencies',{"a":vec("driver tooth counts"),"b":vec("driven tooth counts"),"e":vec("stage efficiencies"),"w":scalar("input speed in revolutions per minute"),"t":scalar("input torque in newton meters")},'compound_gear_train','Compound external gear train speed ratio and power transfer.',calc,
(('total speed reduction ratio', 'number', False), ('output speed magnitude in revolutions per minute', 'number', False), ('output torque magnitude in newton meters', 'number', False), ('overall efficiency', 'number', False), ('fraction of input power lost', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
