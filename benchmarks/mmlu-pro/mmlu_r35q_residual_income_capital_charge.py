# SPDX-License-Identifier: Apache-2.0
"""Capital charge deducts required return from operating income and reconciles economic profit and return spread."""
from mmlu_r35q_support import *
def calc(P,C,r):
    positive(C);probability(r);h=C*r;R=P/C
    return h,P-h,R,R-r
MODELS=(model('abstract divisional economic profit with supplied invested capital hurdle rate and operating profit',{'P':scalar('operating profit currency'),'C':scalar('average invested capital currency'),'r':rate('capital charge rate')},'residual_income_capital_charge','Capital charge deducts required return from operating income and reconciles economic profit and return spread.',calc,
(('required capital charge currency', 'number', False), ('residual operating income currency', 'number', False), ('return on invested capital', 'number', False), ('return over required rate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
