# SPDX-License-Identifier: Apache-2.0
"""Distinguish current ROI, project ROI, combined ROI and incremental residual income."""
from mmlu_r37q_support import *
def calc(A,I,B,J,r0):
    positive(A,B);nonnegative(r0)
    return I/A,J/B,(I+J)/(A+B),J-r0*B
MODELS=(model('investment division with existing assets profits and proposed incremental project return',{'A':scalar('existing assets'),'I':scalar('existing operating profit'),'B':scalar('incremental project assets'),'J':scalar('incremental operating profit'),'r0':scalar('required return fraction')},'divisional_roi_residual_increment','Distinguish current ROI, project ROI, combined ROI and incremental residual income.',calc,(('existing asset return', 'number', False), ('incremental project return', 'number', False), ('combined division return', 'number', False), ('incremental residual income', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
