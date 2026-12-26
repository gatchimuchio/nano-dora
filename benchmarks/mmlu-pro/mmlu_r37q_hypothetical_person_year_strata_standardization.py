# SPDX-License-Identifier: Apache-2.0
"""Calculate stratum rates, pooled crude rate and directly weighted standardized incidence."""
from mmlu_r37q_support import *
def calc(e,t,w):
    matching(e,t,w);nonnegative(*e);positive(*t);total_prob(w);rates=tuple(a/b for a,b in zip(e,t))
    return rates,sum(e)/sum(t),dot(rates,w),dot(rates,w)-sum(e)/sum(t)
MODELS=(model('direct age standardization of hypothetical incidence rates with external standard weights',{'e':vec('stratum event count vector'),'t':vec('stratum exposure person time vector'),'w':vec('standard population weight vector')},'hypothetical_person_year_strata_standardization','Calculate stratum rates, pooled crude rate and directly weighted standardized incidence.',calc,(('stratum incidence rates vector', 'vector', False), ('crude pooled rate', 'number', False), ('directly standardized rate', 'number', False), ('standardized minus crude rate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
