# SPDX-License-Identifier: Apache-2.0
"""Use annuity factor for comparable constant annual equivalent at positive discount rate."""
from mmlu_r36q_support import *
def calc(v,r,n):
    positive(r);n=integer(n,1,100);a=bounded((1-(1+r)**(-n))/r)
    return a,v/a,1/a
MODELS=(model('hypothetical finite project present net value converted into end period constant annual equivalent',{'v':cash('project net present value'),'r':rate('annual discount rate'),'n':scalar('project service life periods')},'equivalent_annual_value_project','Use annuity factor for comparable constant annual equivalent at positive discount rate.',calc,
(('annuity present value factor', 'number', False), ('equivalent annual net value', 'number', False), ('annual capital recovery factor', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
