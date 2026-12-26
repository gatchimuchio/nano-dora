# SPDX-License-Identifier: Apache-2.0
"""Ideal hydrostatic isothermal atmosphere density and pressure scaling."""
from mmlu_r32q_support import *
def atm(T,R,g,z,p):
    positive(T,R,g,p);nonnegative(z)
    H=R*T/g
    if z/H>100:raise ValueError("bounded altitude")
    ratio=math.exp(-float(z/H))
    return H,ratio,p*ratio,p*ratio/(R*T),math.log(2)*float(H)
MODELS=(model(r"hydrostatic isothermal ideal gas atmosphere with uniform gravity and specific gas constant in consistent units",{"T":scalar("absolute temperature"),"R":scalar("specific gas constant"),"g":scalar("gravitational acceleration"),"z":scalar("height above reference"),"p":scalar("reference pressure")},"isothermal_atmosphere","Integrate hydrostatic balance and ideal gas relation at constant temperature.",atm,(
("scale height","number",False),("pressure ratio to reference","number",True),("pressure at height","number",True),("density at height","number",True),("height at half reference pressure","number",True))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
