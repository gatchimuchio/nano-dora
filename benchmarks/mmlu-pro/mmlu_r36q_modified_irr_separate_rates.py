# SPDX-License-Identifier: Apache-2.0
"""Discount negative flows to present and compound positive flows to terminal date."""
from mmlu_r36q_support import *
def calc(x,f,r):
    if f<=-1 or r<=-1 or len(x)<2:raise ValueError("rate or horizon")
    n=len(x)-1;a=sum(-v/(1+f)**i for i,v in enumerate(x) if v<0);b=sum(v*(1+r)**(n-i) for i,v in enumerate(x) if v>0);positive(a,b)
    return a,b,float(b/a)**(1/n)-1,b/a
MODELS=(model('hypothetical finite equally spaced cash flow series with separate finance and reinvestment rates for modified internal return',{'x':vec('ordered cash flow vector from time zero'),'f':rate('financing rate'),'r':rate('reinvestment rate')},'modified_irr_separate_rates','Discount negative flows to present and compound positive flows to terminal date.',calc,
(('present magnitude of negative flows', 'number', False), ('terminal value of positive flows', 'number', False), ('modified internal rate of return', 'rate', True), ('terminal positive to present negative ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
