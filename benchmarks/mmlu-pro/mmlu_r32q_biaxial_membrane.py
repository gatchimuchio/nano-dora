# SPDX-License-Identifier: Apache-2.0
"""Educational ideal membrane stress and elastic strain in a thin closed cylinder."""
from mmlu_r32q_support import *
def cyl(p,r,t,E,v):
    positive(p,r,t,E)
    if t>=r/10 or not -1<v<F(1,2):raise ValueError("thin membrane assumptions")
    h=p*r/t;a=h/2
    return h,a,(h-v*a)/E,(a-v*h)/E,sqrt(h*h-h*a+a*a)
MODELS=(model(r"ideal thin-walled closed-end circular cylinder in uniform membrane tension excluding end effects in consistent units",{"p":scalar("internal gauge pressure"),"r":scalar("mean radius"),"t":scalar("wall thickness"),"E":scalar("young modulus"),"v":scalar("poisson ratio")},"closed_cylinder_membrane","Force balance yields hoop and axial membrane stresses; plane stress Hooke law.",cyl,(
("hoop stress","number",False),("axial stress","number",False),("hoop elastic strain","number",False),("axial elastic strain","number",False),("von mises equivalent stress","number",True))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
