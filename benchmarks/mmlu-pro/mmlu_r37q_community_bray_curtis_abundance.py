# SPDX-License-Identifier: Apache-2.0
"""Derive Bray Curtis abundance dissimilarity and overlap and distinguish total abundance imbalance."""
from mmlu_r37q_support import *
def calc(a,b):
    matching(a,b);nonnegative(*a,*b);den=sum(a)+sum(b);positive(den)
    overlap=sum(min(x,y) for x,y in zip(a,b));asym=sum(abs(x-y) for x,y in zip(a,b))
    return overlap,asym,asym/den,2*overlap/den
MODELS=(model('two aligned ecological community abundance vectors including absent species as zero',{'a':vec('first community abundance vector'),'b':vec('second community abundance vector')},'community_bray_curtis_abundance','Derive Bray Curtis abundance dissimilarity and overlap and distinguish total abundance imbalance.',calc,(('shared abundance counted by minima', 'number', False), ('sum of absolute abundance differences', 'number', False), ('bray curtis dissimilarity', 'rate', False), ('bray curtis similarity', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
