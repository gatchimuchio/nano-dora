# SPDX-License-Identifier: Apache-2.0
"""Rankine-Hugoniot ratios for a calorically perfect normal shock."""
from mmlu_r34q_support import *
def calc(g,m):
    if not 1<g<=3 or m<=1:raise ValueError("supersonic calorically perfect gas")
    m2=m*m;pr=1+2*g/(g+1)*(m2-1);dr=(g+1)*m2/((g-1)*m2+2);tr=pr/dr;down=(1+(g-1)*m2/2)/(g*m2-(g-1)/2)
    return pr,dr,tr,down,sqrt(down),1/dr
MODELS=(model('stationary ideal calorically perfect gas normal shock with upstream supersonic mach number',{'g':scalar('specific heat ratio'),'m':scalar('upstream mach number')},'normal_shock_relations','Rankine-Hugoniot ratios for a calorically perfect normal shock.',calc,
(('downstream to upstream static pressure ratio', 'number', False), ('downstream to upstream density ratio', 'number', False), ('downstream to upstream absolute temperature ratio', 'number', False), ('downstream mach number squared', 'number', False), ('downstream mach number', 'number', True), ('downstream to upstream velocity ratio', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
