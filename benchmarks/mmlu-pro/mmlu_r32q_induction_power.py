# SPDX-License-Identifier: Apache-2.0
"""Steady induction motor slip and idealized power partition."""
from mmlu_r32q_support import *
def motor(f,p,n,g,l):
    positive(f,g);nonnegative(n,l);p=integer(p,2,1000)
    if p%2 or n>=120*f/p:raise ValueError("motoring interval")
    ns=120*f/p;s=(ns-n)/ns;mech=g*(1-s)
    if mech<l:raise ValueError("shaft out negative")
    return ns,s,s*f,g*s,mech-l
MODELS=(model(r"squirrel-cage induction motor in steady motoring state with specified air-gap power and mechanical loss",{"f":scalar("supply frequency in hz"),"p":scalar("number of magnetic poles"),"n":scalar("rotor speed in rpm"),"g":scalar("air-gap power"),"l":scalar("mechanical loss")},"induction_slip_power","Synchronous speed and rotor-frequency slip determine rotor copper and converted mechanical powers.",motor,(
("synchronous speed in rpm","number",False),("slip","rate",False),("rotor frequency in hz","number",False),("rotor copper loss","number",False),("shaft output power","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
