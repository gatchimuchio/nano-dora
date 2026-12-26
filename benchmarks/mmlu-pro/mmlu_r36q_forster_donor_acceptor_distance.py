# SPDX-License-Identifier: Apache-2.0
"""Use inverse sixth power energy transfer efficiency and donor lifetime relation."""
from mmlu_r36q_support import *
def calc(r,R,t):
    positive(r,R,t);a=(R/r)**6;e=a/(1+a)
    return a,e,t/(1+a),a/t
MODELS=(model('ideal single donor acceptor forster resonance energy transfer with distance and forster radius',{'r':scalar('donor acceptor separation'),'R':scalar('forster characteristic radius'),'t':scalar('donor lifetime without acceptor')},'forster_donor_acceptor_distance','Use inverse sixth power energy transfer efficiency and donor lifetime relation.',calc,
(('transfer to intrinsic donor decay rate ratio', 'number', False), ('energy transfer efficiency', 'rate', False), ('donor lifetime with acceptor', 'number', False), ('energy transfer rate coefficient', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
