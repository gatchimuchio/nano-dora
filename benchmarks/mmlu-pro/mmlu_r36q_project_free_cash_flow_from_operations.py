# SPDX-License-Identifier: Apache-2.0
"""Compute free cash flow assuming immediate full taxable profits and no financing effects."""
from mmlu_r36q_support import *
def calc(R,C,D,t,K,W):
    nonnegative(R,C,D,K);probability(t);E=R-C-D;positive(E);tax=E*t;ocf=E-tax+D
    return E,tax,ocf,ocf-K-W,D*t
MODELS=(model('hypothetical project incremental operating cash flow with depreciation tax shield capital spending and working capital increase and positive taxable ebit',{'R':cash('incremental cash revenue'),'C':cash('incremental cash operating cost'),'D':cash('noncash depreciation expense'),'t':rate('marginal income tax rate'),'K':cash('incremental capital expenditures'),'W':cash('signed net working capital increase')},'project_free_cash_flow_from_operations','Compute free cash flow assuming immediate full taxable profits and no financing effects.',calc,
(('incremental ebit', 'number', False), ('incremental cash income tax', 'number', False), ('incremental operating cash flow', 'number', False), ('incremental free cash flow', 'number', False), ('depreciation tax shield', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
