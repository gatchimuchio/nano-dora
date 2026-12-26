# SPDX-License-Identifier: Apache-2.0
"""Perfect gas isentropic stagnation relations with given static state."""
from mmlu_r32q_support import *
def stag(m,g,T,p):
    nonnegative(m);positive(T,p)
    if not 1<g<=2 or m>20:raise ValueError("bounded ideal gas")
    r=1+(g-1)*m*m/2
    return r,T*r,p*float(r)**float(g/(g-1)),float(r)**float(1/(g-1)),(g-1)*m*m/2
MODELS=(model(r"calorically perfect gas flow with isentropic deceleration to stagnation",{"m":scalar("mach number"),"g":scalar("specific heat ratio"),"T":scalar("absolute static temperature"),"p":scalar("static pressure")},"stagnation","Conservation of total enthalpy plus perfect-gas isentropic pressure and density laws.",stag,(
("stagnation to static temperature ratio","number",False),("stagnation temperature","number",False),("stagnation pressure","number",True),("stagnation to static density ratio","number",True),("fractional temperature increase relative to static temperature","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
