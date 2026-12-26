# SPDX-License-Identifier: Apache-2.0
"""Graham effusion relation; return exact squared ratio and exact rational ratio if perfect square."""
from mmlu_r37q_support import *
def calc(a,b,t):
    positive(a,b,t);rr=b/a;x=sqrt(rr)
    if not isinstance(x,F):raise ValueError("exact rational relative rate required")
    return rr,x,t*x,t*t*rr
MODELS=(model('two ideal gases effusing through small apertures at equal temperature pressure and identical aperture properties',{'a':scalar('first gas molar mass'),'b':scalar('second gas molar mass'),'t':scalar('first gas time for fixed amount')},'gas_effusion_mass_ratio','Graham effusion relation; return exact squared ratio and exact rational ratio if perfect square.',calc,(('squared first to second effusion rate ratio', 'number', False), ('first to second effusion rate ratio', 'number', False), ('second gas time for same amount', 'number', False), ('squared second gas time', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
