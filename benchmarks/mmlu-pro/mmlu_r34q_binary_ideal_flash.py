# SPDX-License-Identifier: Apache-2.0
"""Raoult equilibrium plus binary mass balance determines phase compositions and vapor fraction."""
from mmlu_r34q_support import *
def calc(a,b,p,z):
    positive(a,b,p);probability(z)
    if not b<p<a:raise ValueError("first more volatile and pressure between saturation endpoints")
    x=(p-b)/(a-b);y=x*a/p
    if not x<z<y:raise ValueError("two phase interior")
    f=(z-x)/(y-x)
    return x,y,f,1-f,a/b,y*p,(1-y)*p
MODELS=(model('isothermal ideal binary liquid and vapor flash between bubble and dew boundaries with supplied saturation pressures',{'a':scalar('first pure component saturation pressure'),'b':scalar('second pure component saturation pressure'),'p':scalar('imposed total equilibrium pressure'),'z':rate('overall first component mole fraction')},'binary_ideal_flash','Raoult equilibrium plus binary mass balance determines phase compositions and vapor fraction.',calc,
(('first component liquid mole fraction', 'rate', False), ('first component vapor mole fraction', 'rate', False), ('vapor phase mole fraction of feed', 'rate', False), ('liquid phase mole fraction of feed', 'rate', False), ('relative volatility of first component', 'number', False), ('first component partial pressure', 'number', False), ('second component partial pressure', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
