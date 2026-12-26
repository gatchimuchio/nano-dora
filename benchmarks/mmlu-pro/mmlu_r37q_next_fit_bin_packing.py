# SPDX-License-Identifier: Apache-2.0
"""Pack in current bin until the next item would exceed capacity, then open a new bin."""
from mmlu_r37q_support import *
def calc(a,c):
    positive(*a,c)
    if not a or any(x>c for x in a):raise ValueError("oversized item")
    bins=[F(0)]
    for x in a:
        if bins[-1]+x>c:bins.append(F(0))
        bins[-1]+=x
    return len(bins),tuple(bins),len(bins)*c-sum(a),sum(a)/(len(bins)*c)
MODELS=(model('online next fit bin packing of indivisible items in given order',{'a':vec('positive ordered item sizes'),'c':scalar('positive bin capacity')},'next_fit_bin_packing','Pack in current bin until the next item would exceed capacity, then open a new bin.',calc,(('next fit bin count', 'number', False), ('occupied size per opened bin vector', 'vector', False), ('total unused capacity', 'number', False), ('utilized capacity fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
