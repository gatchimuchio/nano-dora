# SPDX-License-Identifier: Apache-2.0
"""Exact cumulative interval arithmetic coding with fixed symbol probabilities."""
from mmlu_r33q_support import *
def calc(p,s):
    positive(*p);total_prob(p);s=ints(s,1,len(p));lo=F(0);hi=F(1)
    if not s or len(s)>80:raise ValueError("sequence budget")
    for i in s:
        r=hi-lo
        lo,hi=bounded(lo+r*sum(p[:i-1])),bounded(lo+r*sum(p[:i]))
    d=hi-lo
    return lo,hi,d,(lo+hi)/2,-math.log2(float(d))
MODELS=(model('ideal arithmetic coding half open interval with fixed probabilities by ascending symbol index',{"p":vec("symbol probabilities"),"s":vec("one based emitted symbol sequence")},'arithmetic_coding_interval','Exact cumulative interval arithmetic coding with fixed symbol probabilities.',calc,
(('final lower interval endpoint', 'number', False), ('final upper interval endpoint', 'number', False), ('final interval width', 'number', False), ('final interval midpoint', 'number', False), ('negative binary logarithm of final width', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
