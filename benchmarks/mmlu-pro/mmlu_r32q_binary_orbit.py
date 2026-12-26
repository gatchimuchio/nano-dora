# SPDX-License-Identifier: Apache-2.0
"""Newtonian circular two-body barycentric orbit with consistent units."""
from mmlu_r32q_support import *
def orbit(a,b,r,G):
    positive(a,b,r,G)
    ra=b*r/(a+b);rb=a*r/(a+b);om=sqrt(G*(a+b)/r**3)
    return ra,rb,om,ra*om,rb*om,-G*a*b/(2*r)
MODELS=(model(r"newtonian isolated circular two-body orbit with separation between point masses in consistent units",{"a":scalar("first mass"),"b":scalar("second mass"),"r":scalar("separation"),"G":scalar("gravitational constant")},"binary_orbit","Barycentric mass balance and circular relative motion; kinetic plus gravitational potential.",orbit,(
("first body orbital radius","number",False),("second body orbital radius","number",False),("common angular speed","number",True),("first body orbital speed","number",True),("second body orbital speed","number",True),("total orbital mechanical energy","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
