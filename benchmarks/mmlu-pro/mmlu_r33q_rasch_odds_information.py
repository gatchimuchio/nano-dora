# SPDX-License-Identifier: Apache-2.0
"""Binary Rasch item response probabilities from explicit exponential ability and difficulties."""
from mmlu_r33q_support import *
def calc(a,b):
    positive(a,*b)
    if len(b)>200:raise ValueError("item budget")
    p=tuple(a/(a+x) for x in b);info=sum(v*(1-v) for v in p);positive(info)
    return p,sum(p),info,1/sqrt(info),len(p)-sum(p)
MODELS=(model('unit discrimination rasch item response model parameterized with exponentiated logit ability and item difficulties',{"a":scalar("exponentiated ability"),"b":vec("exponentiated item difficulties")},'rasch_odds_information','Binary Rasch item response probabilities from explicit exponential ability and difficulties.',calc,
(('item success probability vector', 'vector', False), ('expected total correct responses', 'number', False), ('total test information in logit ability units', 'number', False), ('asymptotic ability standard error', 'number', True), ('expected total incorrect responses', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
