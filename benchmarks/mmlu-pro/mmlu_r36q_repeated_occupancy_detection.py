# SPDX-License-Identifier: Apache-2.0
"""Compute detection probability, unconditional no-detection probability and posterior occupancy among nondetections."""
from mmlu_r36q_support import *
def calc(q,p,n):
    probability(q,p);n=integer(n,1,200);u=(1-p)**n;z=(1-q)+q*u
    positive(z)
    return 1-u,z,q*u/z,q*(1-u)
MODELS=(model('static site occupancy with explicit prior probability and conditionally independent survey detection without false positives',{'q':rate('site occupancy probability'),'p':rate('per visit conditional detection probability'),'n':scalar('number of survey visits')},'repeated_occupancy_detection','Compute detection probability, unconditional no-detection probability and posterior occupancy among nondetections.',calc,
(('conditional at least one detection probability', 'rate', False), ('marginal no detection probability', 'rate', False), ('posterior occupancy given no detections', 'rate', False), ('marginal at least one detection probability', 'rate', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
