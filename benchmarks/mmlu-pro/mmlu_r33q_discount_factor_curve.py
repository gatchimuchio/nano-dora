# SPDX-License-Identifier: Apache-2.0
"""Two-period discount-factor curve implied forwards, spot rates and par pricing."""
from mmlu_r33q_support import *
def calc(d1,d2,c):
    positive(d1,d2);probability(d1,d2);nonnegative(c)
    return 1/d1-1,sqrt(1/d2)-1,d1/d2-1,(1-d2)/(d1+d2),c*d1+(1+c)*d2
MODELS=(model('two annual period default free unit discount factor term structure and annual coupon bond',{"d1":scalar("one year discount factor"),"d2":scalar("two year discount factor"),"c":rate("specified annual coupon rate")},'discount_factor_curve','Two-period discount-factor curve implied forwards, spot rates and par pricing.',calc,
(('one year annual spot rate', 'number', False), ('two year annual spot rate', 'number', True), ('implied one year forward rate beginning in one year', 'number', False), ('two year par annual coupon rate', 'number', False), ('price per unit face value of specified coupon bond', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
