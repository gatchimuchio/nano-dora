# SPDX-License-Identifier: Apache-2.0
"""Ideal uniform load on simply supported elastic beam."""
from mmlu_r32q_support import *
def beam(L,w,E,I):
    positive(L,w,E,I)
    return w*L/2,w*L*L/8,5*w*L**4/(384*E*I),w*L**3/(24*E*I),w*L
MODELS=(model(r"simply supported prismatic linear elastic beam with uniform distributed load over the full span in consistent units",{"L":scalar("span"),"w":scalar("load per length"),"E":scalar("young modulus|elastic modulus"),"I":scalar("second moment of area")},"beam_udl","Symmetric equilibrium and Euler-Bernoulli elastic bending solution.",beam,(
("reaction at either support","number",False),("maximum bending moment","number",False),("maximum downward deflection","number",False),("magnitude of end rotation","number",False),("total applied load","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
