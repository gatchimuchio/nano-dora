# SPDX-License-Identifier: Apache-2.0
"""Calculate market weights and weighted financing rate with interest tax-shield convention."""
from mmlu_r37q_support import *
def calc(e,d,ke,kd,t):
    nonnegative(e,d,ke,kd);probability(t);positive(e+d);w=e/(e+d);a=w*ke;b=(1-w)*kd*(1-t)
    return w,a,b,a+b
MODELS=(model('abstract company financing with market equity and debt weights and stipulated corporate tax shield',{'e':scalar('market equity value'),'d':scalar('market debt value'),'ke':scalar('cost of equity fraction'),'kd':scalar('pretax cost of debt fraction'),'t':scalar('corporate tax fraction')},'weighted_average_capital_cost_tax_shield','Calculate market weights and weighted financing rate with interest tax-shield convention.',calc,(('equity financing weight', 'rate', False), ('weighted equity cost contribution', 'number', False), ('weighted after tax debt cost contribution', 'number', False), ('weighted average cost of capital', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
