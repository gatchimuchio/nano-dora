# SPDX-License-Identifier: Apache-2.0
"""Remove non-operating disposal gain and noncash expense then adjust operating asset and liability changes."""
from mmlu_r35q_support import *
def calc(N,D,G,A,I,L):
    nonnegative(D);z=N+D-G;w=-A-I+L;return z,w,z+w,D-G
MODELS=(model('abstract indirect cash flow reconciliation from profit with depreciation and gains plus working capital changes',{'N':scalar('net income currency'),'D':scalar('depreciation expense currency'),'G':scalar('asset disposal gain currency'),'A':scalar('receivables increase currency'),'I':scalar('inventory increase currency'),'L':scalar('operating payables increase currency')},'indirect_operating_cash_flows','Remove non-operating disposal gain and noncash expense then adjust operating asset and liability changes.',calc,
(('net income adjusted for listed noncash items', 'number', False), ('net operating working capital cash adjustment', 'number', False), ('reconciled operating cash flow currency', 'number', False), ('total depreciation less disposal gain adjustment', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
