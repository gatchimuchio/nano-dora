# SPDX-License-Identifier: Apache-2.0
"""Use partition sum of empty and ligand-bound states to compute occupancy probabilities."""
from mmlu_r36q_support import *
def calc(a,b,K,L):
    nonnegative(a,b);positive(K,L);u=a/K;v=b/L;d=1+u+v
    positive(u+v)
    return 1/d,u/d,v/d,(u+v)/d,u/(u+v)
MODELS=(model('one binding site in equilibrium with two mutually exclusive ligands of fixed free concentrations',{'a':scalar('first free ligand concentration'),'b':scalar('second free ligand concentration'),'K':scalar('first dissociation concentration'),'L':scalar('second dissociation concentration')},'two_ligand_competitive_binding','Use partition sum of empty and ligand-bound states to compute occupancy probabilities.',calc,
(('empty binding site probability', 'rate', False), ('first ligand occupancy probability', 'rate', False), ('second ligand occupancy probability', 'rate', False), ('bound state total probability', 'rate', False), ('first ligand fraction among occupied states if any', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
