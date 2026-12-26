# SPDX-License-Identifier: Apache-2.0
"""Compute liability strictly under supplied arithmetic rule without inferring enforceability or jurisdiction."""
from mmlu_r36q_support import *
def calc(n,g,r,c,p):
    n=integer(n,0);g=integer(g,0);nonnegative(r,c,p);d=max(0,n-g);u=d*r;v=min(c,u)
    return d,u,v,max(0,v-p)
MODELS=(model('hypothetical stipulated delay compensation rule daily rate after grace period gross cap then prior credit and zero floor',{'n':scalar('elapsed delay days'),'g':scalar('stipulated grace days'),'r':cash('stipulated daily amount'),'c':cash('maximum gross amount'),'p':cash('prior compensation credit')},'stipulated_delay_liability_credit_cap','Compute liability strictly under supplied arithmetic rule without inferring enforceability or jurisdiction.',calc,
(('compensable day count', 'number', False), ('uncapped gross amount', 'number', False), ('capped gross amount', 'number', False), ('remaining amount after prior credit', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
