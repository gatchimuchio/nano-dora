# SPDX-License-Identifier: Apache-2.0
"""Production and direct materials purchasing budget from finished and raw inventory targets."""
from mmlu_r33q_support import *
def calc(d,b,e,m,i,j,p):
    d,b,e=ints((d,b,e));positive(m,p);nonnegative(i,j);x=d+e-b;nonnegative(x)
    consumption=x*m;purchase=consumption+j-i;nonnegative(purchase)
    return x,consumption,purchase,purchase*p,consumption*p
MODELS=(model('production and direct material purchasing budget with fixed material input per finished unit',{"d":scalar("forecast sales units"),"b":scalar("opening finished goods units"),"e":scalar("target closing finished goods units"),"m":scalar("material per finished unit"),"i":scalar("opening raw material inventory"),"j":scalar("target closing raw material inventory"),"p":scalar("material purchase price per unit")},'production_material_budget','Production and direct materials purchasing budget from finished and raw inventory targets.',calc,
(('budgeted finished unit production', 'number', False), ('budgeted material consumption', 'number', False), ('budgeted material purchase quantity', 'number', False), ('budgeted material purchases cost', 'number', False), ('budgeted consumed material cost at stipulated price', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
