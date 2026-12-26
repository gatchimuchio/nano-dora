# SPDX-License-Identifier: Apache-2.0
"""Closed theoretical reversible first-order two-state relaxation."""
from mmlu_r33q_support import *
def calc(k,h,c,a,t):
    positive(k,h,c);nonnegative(a,t)
    if a>c:raise ValueError("mass balance")
    s=k+h;ae=h*c/s;be=c-ae;at=ae+(a-ae)*math.exp(-float(s*t));bt=c-at
    return ae,be,at,bt,k*at-h*bt,1/s
MODELS=(model('abstract closed reversible first order two state kinetic system with unit stoichiometric correspondence',{"k":scalar("forward rate coefficient"),"h":scalar("reverse rate coefficient"),"c":scalar("conserved total concentration"),"a":scalar("initial a concentration"),"t":scalar("elapsed model time")},'reversible_first_order','Closed theoretical reversible first-order two-state relaxation.',calc,
(('equilibrium a concentration', 'number', False), ('equilibrium b concentration', 'number', False), ('a concentration at elapsed time', 'number', True), ('b concentration at elapsed time', 'number', True), ('net b production rate at elapsed time', 'number', True), ('relaxation time constant', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
