# SPDX-License-Identifier: Apache-2.0
"""Evaluate degree of operating leverage, contribution, profit and break-even quantity."""
from mmlu_r36q_support import *
def calc(q,p,v,F0):
    positive(q,p);nonnegative(v,F0);m=p-v;positive(m);c=q*m;z=c-F0;positive(z)
    return c,z,c/z,F0/m,c/q
MODELS=(model('single product business with fixed unit contribution and fixed operating cost at positive operating profit',{'q':scalar('sales volume units'),'p':cash('selling price per unit'),'v':cash('variable cost per unit'),'F0':cash('fixed operating cost')},'operating_leverage_linear_cost','Evaluate degree of operating leverage, contribution, profit and break-even quantity.',calc,
(('total contribution margin', 'number', False), ('operating profit', 'number', False), ('degree of operating leverage', 'number', False), ('continuous break even sales quantity', 'number', False), ('unit contribution margin', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
