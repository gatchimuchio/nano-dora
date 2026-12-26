# SPDX-License-Identifier: Apache-2.0
"""Apply explicitly supplied allocation and caps independently without asserting jurisdictional law."""
from mmlu_r37q_support import *
def calc(D,p,c):
    matching(p,c);nonnegative(D,*c);total_prob(p);raw=tuple(D*x for x in p);paid=tuple(min(a,b) for a,b in zip(raw,c))
    return raw,paid,sum(paid),D-sum(paid)
MODELS=(model('stipulated fictional allocation of loss between multiple responsible parties with fixed fractions and per party caps',{'D':scalar('total loss amount'),'p':vec('responsibility fraction vector summing to one'),'c':vec('per party compensation cap amounts')},'hypothetical_damages_fault_cap','Apply explicitly supplied allocation and caps independently without asserting jurisdictional law.',calc,(('uncapped allocation vector', 'vector', False), ('capped allocation vector', 'vector', False), ('total compensated loss', 'number', False), ('uncompensated residual loss', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
