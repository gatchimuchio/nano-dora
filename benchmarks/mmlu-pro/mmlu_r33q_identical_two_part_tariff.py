# SPDX-License-Identifier: Apache-2.0
"""Economic textbook identical buyers two-part tariff under constant marginal cost."""
from mmlu_r33q_support import *
def calc(a,b,c,n,f):
    positive(b,a-c);nonnegative(c,f);n=integer(n,1,10**8);q=(a-c)/b;fee=(a-c)*q/2
    return c,q,fee,n*q,n*fee-f
MODELS=(model('identical buyers two part tariff with linear inverse individual demand and optimum full surplus extraction under constant marginal cost',{"a":scalar("individual inverse demand intercept"),"b":scalar("individual inverse demand slope magnitude"),"c":scalar("constant marginal cost"),"n":scalar("number of identical buyers"),"f":scalar("firm fixed cost")},'identical_two_part_tariff','Economic textbook identical buyers two-part tariff under constant marginal cost.',calc,
(('optimal usage price', 'number', False), ('individual quantity', 'number', False), ('optimal entry fee per buyer', 'number', False), ('total market quantity', 'number', False), ('firm profit net of fixed cost', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
