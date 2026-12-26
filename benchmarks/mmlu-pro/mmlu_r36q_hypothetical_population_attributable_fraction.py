# SPDX-License-Identifier: Apache-2.0
"""Compute mixture risk and attributable fractions from assumed homogeneous causal risks, not individual advice."""
from mmlu_r36q_support import *
def calc(p,r,R):
    probability(p,r);positive(r,R);s=r*R;probability(s);u=(1-p)*r+p*s;positive(u)
    return s,u,u-r,(u-r)/u,(s-r)/s
MODELS=(model('hypothetical binary exposure causal risk ratio model with common reference risk and no confounding',{'p':rate('population exposure prevalence'),'r':rate('unexposed outcome risk'),'R':scalar('causal relative risk')},'hypothetical_population_attributable_fraction','Compute mixture risk and attributable fractions from assumed homogeneous causal risks, not individual advice.',calc,
(('exposed risk', 'rate', False), ('population mixture risk', 'rate', False), ('population attributable risk difference', 'number', False), ('population attributable fraction', 'rate', False), ('exposed attributable fraction', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
