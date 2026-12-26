# SPDX-License-Identifier: Apache-2.0
"""Conserve equivalents and use ideal 25 Celsius water pKw 14 for excess strong electrolyte."""
from mmlu_r35q_support import *
def calc(a,v,b,w):
    positive(a,v,b,w);A=a*v;B=b*w;c=(A-B)/(v+w)
    if abs(c)<F(1,1000000) or abs(c)>F(1,10):raise ValueError("dilute excess dominated by strong electrolyte")
    p=-math.log10(float(c)) if c>0 else 14+math.log10(float(-c))
    return A,B,min(A,B),c,p
MODELS=(model('ideal dilute aqueous strong monoprotic acid and strong monobasic base mixing with additive volume',{'a':scalar('acid concentration moles per litre'),'v':scalar('acid volume litres'),'b':scalar('base concentration moles per litre'),'w':scalar('base volume litres')},'strong_monovalent_mix','Conserve equivalents and use ideal 25 Celsius water pKw 14 for excess strong electrolyte.',calc,
(('initial acid equivalents moles', 'number', False), ('initial base equivalents moles', 'number', False), ('neutralized equivalents moles', 'number', False), ('signed acid excess concentration moles per litre', 'number', False), ('ideal ph', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
