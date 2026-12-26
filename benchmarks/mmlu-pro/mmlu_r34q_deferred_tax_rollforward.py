# SPDX-License-Identifier: Apache-2.0
"""Net deferred tax liability change from taxable minus deductible differences plus current tax on observed taxable income."""
from mmlu_r34q_support import *
def calc(a,b,c,d,y,t):
    nonnegative(a,b,c,d,y);probability(t)
    u=t*(a-b);v=t*(c-d);z=t*y
    return u,v,v-u,z,z+v-u
MODELS=(model('hypothetical tax accounting with constant tax rate fully recognized temporary differences and no other tax adjustments',{'a':scalar('opening taxable temporary differences'),'b':scalar('opening deductible temporary differences'),'c':scalar('closing taxable temporary differences'),'d':scalar('closing deductible temporary differences'),'y':scalar('current taxable income'),'t':rate('constant tax rate')},'deferred_tax_rollforward','Net deferred tax liability change from taxable minus deductible differences plus current tax on observed taxable income.',calc,
(('opening net deferred tax liability signed', 'number', False), ('closing net deferred tax liability signed', 'number', False), ('deferred tax expense signed', 'number', False), ('current tax expense', 'number', False), ('total tax expense', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
