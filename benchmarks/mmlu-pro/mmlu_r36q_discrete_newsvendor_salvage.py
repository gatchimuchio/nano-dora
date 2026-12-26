# SPDX-License-Identifier: Apache-2.0
"""Enumerate integer order quantity breakpoints using expected profit and tie abstention."""
from mmlu_r36q_support import *
def calc(d,p,s,c,v):
    matching(d,p);d=ints(d,0,10000);distinct(d);total_prob(p)
    if not 0<=v<c<s:raise ValueError("price costs")
    def profit(q):return sum(w*(s*min(q,x)+v*max(0,q-x)-c*q) for x,w in zip(d,p))
    vals={q:profit(q) for q in set(d)|{0}};mx=max(vals.values());hit=[q for q,w in vals.items() if w==mx]
    if len(hit)!=1:raise ValueError("nonunique order quantity")
    q=hit[0]
    return (s-c)/(s-v),q,mx,sum(w*max(0,x-q) for x,w in zip(d,p)),sum(w*max(0,q-x) for x,w in zip(d,p))
MODELS=(model('one period inventory newsvendor with known discrete demand masses unit selling procurement and salvage values',{'d':vec('distinct nonnegative integer demand vector'),'p':vec('demand probability vector'),'s':cash('unit selling price'),'c':cash('unit procurement expense'),'v':cash('unit salvage value')},'discrete_newsvendor_salvage','Enumerate integer order quantity breakpoints using expected profit and tie abstention.',calc,
(('critical service fractile', 'rate', False), ('unique optimal order quantity', 'number', False), ('maximum expected profit', 'number', False), ('expected lost demand units at optimum', 'number', False), ('expected surplus inventory units at optimum', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
