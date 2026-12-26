# SPDX-License-Identifier: Apache-2.0
"""Compute opposing gross flows and conserve total population while updating region totals."""
from mmlu_r37q_support import *
def calc(a,b,p,q):
    nonnegative(a,b);positive(a+b);probability(p,q);x=a*p;y=b*q
    return x+y,x-y,a-x+y,b-y+x
MODELS=(model('two region migration accounting with initial populations and bidirectional movement fractions',{'a':scalar('initial first region population'),'b':scalar('initial second region population'),'p':scalar('first to second movement fraction'),'q':scalar('second to first movement fraction')},'population_migration_transition_rates','Compute opposing gross flows and conserve total population while updating region totals.',calc,(('gross bidirectional movement', 'number', False), ('net first to second movement', 'number', False), ('final first region population', 'number', False), ('final second region population', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
