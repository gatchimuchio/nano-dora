# SPDX-License-Identifier: Apache-2.0
"""Use Bredt shear flow and thin-wall torsion constant for twist and strain energy."""
from mmlu_r37q_support import *
def calc(A,p,t,G,T,L):
    positive(A,p,t,G,L)
    if t>=p/10:raise ValueError("thin wall convention")
    J=4*A*A*t/p;q=T/(2*A);tau=q/t;theta=T*L/(G*J)
    return q,tau,J,theta,T*theta/2
MODELS=(model('single thin walled closed uniform section under saint venant torque',{'A':scalar('median enclosed cross sectional area'),'p':scalar('median perimeter'),'t':scalar('uniform wall thickness'),'G':scalar('shear modulus'),'T':scalar('signed applied torque'),'L':scalar('shaft length')},'thin_walled_torsion_closed_cell','Use Bredt shear flow and thin-wall torsion constant for twist and strain energy.',calc,(('signed shear flow', 'number', False), ('signed wall shear stress', 'number', False), ('torsional constant', 'number', False), ('signed total twist angle', 'number', False), ('stored torsional strain energy', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
