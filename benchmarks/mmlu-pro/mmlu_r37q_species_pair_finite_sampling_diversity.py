# SPDX-License-Identifier: Apache-2.0
"""Compute exact unordered same-species and different-species pair counts without replacement."""
from mmlu_r37q_support import *
def calc(a):
    a=ints(a,1,1000000);N=sum(a)
    if N<2:raise ValueError("at least two individuals")
    total=math.comb(N,2);same=sum(math.comb(x,2) for x in a)
    return total,same,total-same,F(same,total)
MODELS=(model('ecological community with positive species counts and two distinct individuals sampled without replacement',{'a':vec('species abundance count vector')},'species_pair_finite_sampling_diversity','Compute exact unordered same-species and different-species pair counts without replacement.',calc,(('unordered individual pair count', 'number', False), ('unordered same species pair count', 'number', False), ('unordered different species pair count', 'number', False), ('without replacement same species probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
