# SPDX-License-Identifier: Apache-2.0
"""Ideal acid-base diprotic charge-state distribution with given hydrogen activity."""
from mmlu_r32q_support import *
def species(h,k1,k2,a):
    positive(h,k1,k2);nonnegative(a)
    d=h*h+k1*h+k1*k2
    f0=h*h/d;f1=k1*h/d;f2=k1*k2/d
    return f0,f1,f2,tuple(a*x for x in (f0,f1,f2)),f1+2*f2
MODELS=(model(r"ideal diprotic acid distribution at specified hydrogen ion activity and dissociation constants",{"h":scalar("hydrogen ion activity"),"k1":scalar("first dissociation constant"),"k2":scalar("second dissociation constant"),"a":scalar("total analytical acid concentration")},"diprotic_species","Mass-action ratios and total concentration close diprotic species fractions.",species,(
("neutral acid fraction","rate",False),("singly dissociated fraction","rate",False),("doubly dissociated fraction","rate",False),("species concentrations vector in increasing negative charge","vector",False),("mean magnitude of negative charge per molecule","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
