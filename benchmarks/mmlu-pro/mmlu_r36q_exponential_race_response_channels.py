# SPDX-License-Identifier: Apache-2.0
"""Competing exponential race has total rate and individual first response probabilities."""
from mmlu_r36q_support import *
def calc(r):
    positive(*r);z=sum(r);positive(z);return z,1/z,1/(z*z),tuple(x/z for x in r)
MODELS=(model('independent exponential response channels in race model with fixed strictly positive rate vector',{'r':vec('independent channel response rate vector')},'exponential_race_response_channels','Competing exponential race has total rate and individual first response probabilities.',calc,
(('aggregate winning response hazard', 'number', False), ('mean first response latency', 'number', False), ('variance of first response latency', 'number', False), ('first response probability per channel vector', 'vector', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
