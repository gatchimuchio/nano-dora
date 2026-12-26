# SPDX-License-Identifier: Apache-2.0
"""Academic ideal weak-acid conjugate-base buffer stoichiometry and pH."""
from mmlu_r33q_support import *
def calc(a,b,s,p):
    positive(a,b);nonnegative(s);positive(b-s)
    x=a+s;y=b-s;r=y/x;v=p+math.log10(float(r));initial=p+math.log10(float(b/a))
    return x,y,r,v,v-initial
MODELS=(model('abstract ideal monoprotic weak acid buffer receiving a stipulated small strong acid equivalent with both buffer forms remaining',{"a":scalar("initial weak acid amount"),"b":scalar("initial conjugate base amount"),"s":scalar("strong acid equivalent amount"),"p":scalar("acid pka")},'ideal_buffer_perturbation','Academic ideal weak-acid conjugate-base buffer stoichiometry and pH.',calc,
(('final weak acid amount', 'number', False), ('final conjugate base amount', 'number', False), ('final base to acid amount ratio', 'number', False), ('final ideal ph', 'number', True), ('signed change in ideal ph', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
