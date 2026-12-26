# SPDX-License-Identifier: Apache-2.0
"""Calculate pressure temperature work heat and energy for non-isothermal ideal-gas polytropic evolution."""
from mmlu_r35q_support import *
def calc(P,V,W,n,c):
    positive(P,V,W,c);n=integer(n,-5,5)
    if n==1:raise ValueError("isothermal separate limit")
    p=P*(V/W)**n;work=(p*W-P*V)/(1-n);du=c*(p*W-P*V)
    return p,p*W/(P*V),work,du,work+du
MODELS=(model('closed ideal gas reversible polytropic process with integer volume exponent',{'P':scalar('initial absolute pressure pascals'),'V':scalar('initial volume cubic metres'),'W':scalar('final volume cubic metres'),'n':scalar('integer polytropic exponent'),'c':scalar('constant molar heat capacity at volume divided by gas constant')},'polytropic_ideal_gas','Calculate pressure temperature work heat and energy for non-isothermal ideal-gas polytropic evolution.',calc,
(('final absolute pressure pascals', 'number', False), ('final to initial absolute temperature ratio', 'number', False), ('work by gas joules', 'number', False), ('internal energy change joules', 'number', False), ('heat into gas joules', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
