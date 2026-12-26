# SPDX-License-Identifier: Apache-2.0
"""Multiply conditional survival rates and compute interval losses as an expectation."""
from mmlu_r37q_support import *
def calc(N,p):
    nonnegative(N);probability(*p)
    if not p:raise ValueError("interval list")
    n0=N;loss=[];keep=[]
    for x in p:y=n0*x;loss.append(n0-y);keep.append(y);n0=y
    return tuple(keep),tuple(loss),finite_product(p),N-n0
MODELS=(model('synthetic cohort followed across conditional interval survival fractions',{'N':scalar('initial cohort size expectation'),'p':vec('ordered conditional interval survival fractions')},'life_table_cumulative_cohort_survival','Multiply conditional survival rates and compute interval losses as an expectation.',calc,(('remaining cohort vector', 'vector', False), ('interval losses vector', 'vector', False), ('endpoint survival fraction', 'rate', False), ('total loss expectation', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
