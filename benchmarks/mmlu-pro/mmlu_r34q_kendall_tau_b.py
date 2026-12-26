# SPDX-License-Identifier: Apache-2.0
"""Pairwise concordance, discordance, one-variable-only ties, and tau-b."""
from mmlu_r34q_support import *
def calc(x,y):
    matching(x,y)
    c=d=tx=ty=0
    for i in range(len(x)):
        for j in range(i):
            a=x[i]-x[j];b=y[i]-y[j]
            if not a and b:tx+=1
            elif a and not b:ty+=1
            elif a*b>0:c+=1
            elif a*b<0:d+=1
    positive(c+d+tx,c+d+ty)
    return c,d,tx,ty,(c-d)/sqrt(F((c+d+tx)*(c+d+ty)))
MODELS=(model('paired observations for kendall tau b with explicit tie accounting',{'x':vec('first ordered observations'),'y':vec('second corresponding observations')},'kendall_tau_b','Pairwise concordance, discordance, one-variable-only ties, and tau-b.',calc,
(('concordant pair count', 'number', False), ('discordant pair count', 'number', False), ('pairs tied only in first variable', 'number', False), ('pairs tied only in second variable', 'number', False), ('kendall tau b coefficient', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
