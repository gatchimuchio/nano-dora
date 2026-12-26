# SPDX-License-Identifier: Apache-2.0
"""Calculate affine score, margin and threshold indicator without policy interpretation."""
from mmlu_r37q_support import *
def calc(x,w,b,T):
    matching(x,w);c=tuple(a*b for a,b in zip(x,w));score=sum(c)+b
    return c,score,score-T,int(score>=T)
MODELS=(model('stipulated abstract scoring process with affine features and classification threshold',{'x':vec('observed feature vector'),'w':vec('signed coefficient vector'),'b':scalar('intercept'),'T':scalar('inclusive decision threshold')},'bounded_linear_scoring_decision_threshold','Calculate affine score, margin and threshold indicator without policy interpretation.',calc,(('individual signed contribution vector', 'vector', False), ('aggregate affine score', 'number', False), ('signed decision margin', 'number', False), ('threshold attainment indicator', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
