# SPDX-License-Identifier: Apache-2.0
"""Use within-sequence differences to separate treatment contrast and common period shift."""
from mmlu_r36q_support import *
def calc(a,b,c,d):
    u=b-a;v=d-c;p=(u+v)/2;t=(v-u)/2
    return u,v,t,p,(a+b-c-d)/2
MODELS=(model('two sequence two period crossover experiment with additive common period effect no carryover and sequence matched period means',{'a':scalar('sequence ab period one mean'),'b':scalar('sequence ab period two mean'),'c':scalar('sequence ba period one mean'),'d':scalar('sequence ba period two mean')},'two_treatment_crossover_additive','Use within-sequence differences to separate treatment contrast and common period shift.',calc,
(('sequence ab later minus earlier contrast', 'number', False), ('sequence ba later minus earlier contrast', 'number', False), ('treatment a minus treatment b effect', 'number', False), ('common period two effect', 'number', False), ('mean sequence ab minus ba score', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
