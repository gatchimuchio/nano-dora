# SPDX-License-Identifier: Apache-2.0
"""Track first and second proton-equivalent consumption separately with no equilibrium pH assumption."""
from mmlu_r37q_support import *
def calc(a,b):
    positive(a);nonnegative(b);h2=max(F(0),a-b);h1=min(b,2*a-b) if a<=b<=2*a else b if b<a else F(0);h1=max(F(0),h1);h0=max(F(0),min(a,b-a))
    return (h2,h1,h0),max(F(0),2*a-b),max(F(0),b-2*a),b/(2*a)
MODELS=(model('stoichiometric neutralization of one diprotic formal acid by strong monovalent base without equilibrium speciation',{'a':scalar('initial moles diprotic acid'),'b':scalar('moles strong base added')},'acid_base_diprotic_titration_stoich','Track first and second proton-equivalent consumption separately with no equilibrium pH assumption.',calc,(('formal species amounts fully protonated mono deprotonated and fully deprotonated', 'vector', False), ('remaining transferable proton equivalents', 'number', False), ('excess strong base equivalents', 'number', False), ('fraction of total equivalence addition', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
