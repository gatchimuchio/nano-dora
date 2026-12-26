# SPDX-License-Identifier: Apache-2.0
"""Compute effective osmolality, osmotic pressure and signed net driving pressure."""
from mmlu_r37q_support import *
def calc(c,i,R,T,P):
    nonnegative(P);positive(c,i,R,T);pi=i*c*R*T
    return i*c,pi,pi-P,P/pi
MODELS=(model('ideal dilute solute osmotic pressure with prescribed dissociation particle count factor',{'c':scalar('formal solute molar concentration'),'i':scalar('effective van t hoff factor'),'R':scalar('gas constant'),'T':scalar('absolute temperature'),'P':scalar('stipulated opposing pressure')},'van_t_hoff_osmotic_pressure_ideal','Compute effective osmolality, osmotic pressure and signed net driving pressure.',calc,(('effective osmolar concentration', 'number', False), ('osmotic pressure', 'number', False), ('osmotic minus opposing pressure', 'number', False), ('opposing pressure fraction of osmotic pressure', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
