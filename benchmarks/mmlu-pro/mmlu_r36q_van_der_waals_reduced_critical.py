# SPDX-License-Identifier: Apache-2.0
"""Derive critical constants from zero first and second volume derivatives and evaluate pressure at state."""
from mmlu_r36q_support import *
def calc(a,b,R,T,v):
    positive(a,b,R,T,v)
    if v<=b:raise ValueError("volume above excluded volume")
    return 3*b,a/(27*b*b),8*a/(27*R*b),R*T/(v-b)-a/(v*v),F(3,8)
MODELS=(model('single substance van der waals equation with positive molar parameters and gas constant',{'a':scalar('attraction parameter consistent units'),'b':scalar('excluded volume parameter consistent units'),'R':scalar('gas constant consistent units'),'T':scalar('absolute temperature'),'v':scalar('molar volume')},'van_der_waals_reduced_critical','Derive critical constants from zero first and second volume derivatives and evaluate pressure at state.',calc,
(('critical molar volume', 'number', False), ('critical pressure', 'number', False), ('critical absolute temperature', 'number', False), ('van der waals pressure at state', 'number', False), ('critical compressibility factor', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
