# SPDX-License-Identifier: Apache-2.0
"""Interior indifferent consumer location and current sales shares; symmetric equilibrium price and profit."""
from mmlu_r34q_support import *
def calc(t,c,n,p,q):
    positive(t,n);nonnegative(c,p,q)
    x=(t+q-p)/(2*t)
    if not 0<x<1:raise ValueError("interior shares")
    pe=c+t
    return x,1-x,n*x,n*(1-x),pe,t*n/2
MODELS=(model('unit hotelling linear city with uniform covered consumers endpoint sellers equal marginal costs and linear travel disutility',{'t':scalar('travel disutility coefficient'),'c':scalar('common seller marginal cost'),'n':scalar('total uniform consumer mass'),'p':scalar('first endpoint seller price'),'q':scalar('second endpoint seller price')},'hotelling_line_price_share','Interior indifferent consumer location and current sales shares; symmetric equilibrium price and profit.',calc,
(('first endpoint market share', 'rate', False), ('second endpoint market share', 'rate', False), ('first endpoint quantity', 'number', False), ('second endpoint quantity', 'number', False), ('symmetric equilibrium mill price', 'number', False), ('symmetric equilibrium individual operating profit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
