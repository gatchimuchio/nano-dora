# SPDX-License-Identifier: Apache-2.0
"""Apply electrochemical product equality and internal electroneutrality."""
from mmlu_r36q_support import *
def calc(c,X):
    positive(c);nonnegative(X)
    h=sqrt(X*X+4*c*c);a=(h+X)/2;b=(h-X)/2
    return a,b,a+b,a+b-2*c,a*b
MODELS=(model('ideal donnan membrane equilibrium with internal immobile monovalent negative charge and external monovalent salt reservoir',{'c':scalar('external salt ion concentration'),'X':scalar('internal fixed negative charge concentration')},'donnan_equilibrium_fixed_negative_charge','Apply electrochemical product equality and internal electroneutrality.',calc,
(('internal positive permeant ion concentration', 'number', True), ('internal negative permeant ion concentration', 'number', True), ('total internal permeant ion concentration', 'number', True), ('internal minus external permeant osmolarity', 'number', True), ('internal permeant concentration product', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
