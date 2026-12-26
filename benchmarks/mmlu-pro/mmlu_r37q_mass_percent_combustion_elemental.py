# SPDX-License-Identifier: Apache-2.0
"""Infer elemental carbon and hydrogen by molar mass ratios and remaining mass fraction."""
from mmlu_r37q_support import *
def calc(co,h,M,C,H,O):
    nonnegative(co,h);positive(M,C,H,O);cm=co*C/(C+2*O);hm=h*2*H/(2*H+O)
    if cm+hm>M:raise ValueError("element mass exceeds sample")
    return cm,hm,cm/M,hm/M,(M-cm-hm)/M
MODELS=(model('elemental accounting from abstract carbon dioxide and water product masses with specified atomic masses',{'co':scalar('collected carbon dioxide mass'),'h':scalar('collected water mass'),'M':scalar('original sample mass'),'C':scalar('carbon atomic mass'),'H':scalar('hydrogen atomic mass'),'O':scalar('oxygen atomic mass')},'mass_percent_combustion_elemental','Infer elemental carbon and hydrogen by molar mass ratios and remaining mass fraction.',calc,(('inferred carbon mass', 'number', False), ('inferred hydrogen mass', 'number', False), ('carbon mass fraction', 'rate', False), ('hydrogen mass fraction', 'rate', False), ('unassigned remainder mass fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
