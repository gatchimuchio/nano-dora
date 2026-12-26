# SPDX-License-Identifier: Apache-2.0
"""Steady flow hydraulics under declared friction and open-channel laws."""
from mmlu_r30q_support import *

def darcy(f,l,d,v,g,kind):
    positive(f,l,d,g);nonnegative(v)
    head=f*(l/d)*v*v/(2*g)
    return head if kind=="head" else head*g

def manning(n,a,r,s,kind):
    positive(n,a,r);nonnegative(s)
    v=float(r)**(2/3)*math.sqrt(float(s))/float(n)
    return v if kind=="velocity" else float(a)*v

def specific(g,h,v):
    positive(g,h);nonnegative(v)
    return h+v*v/(2*g)

MODELS=(
 Model(r"steady incompressible pipe flow with darcy friction factor",{"f":scalar("darcy friction factor"),"l":unit("pipe length|length","m","meters"),"d":unit("inside pipe diameter|pipe diameter","m","meters"),"v":unit("mean speed|mean velocity","m/s"),"g":unit("gravitational acceleration","m/s^2")},{
 r"friction head loss(?: in meters)?":out("darcy_weisbach_head","Darcy-Weisbach f*(L/D)*v^2/(2g)",lambda **v:darcy(**v,kind="head"),units=("m","meters")),
 r"friction energy loss per unit mass":out("darcy_weisbach_energy","Darcy-Weisbach head multiplied by gravitational acceleration",lambda **v:darcy(**v,kind="energy"))}),
 Model(r"uniform open-channel flow using manning's si equation",{"n":scalar("manning roughness coefficient|roughness coefficient"),"a":unit("wetted cross-sectional area|wetted area","m^2"),"r":unit("hydraulic radius","m","meters"),"s":scalar("energy slope|channel slope")},{
 r"(?:mean )?flow velocity":out("manning_velocity","SI Manning velocity R^(2/3) S^(1/2)/n",lambda **v:manning(**v,kind="velocity"),units=("m/s",),approx=True),
 r"discharge|volumetric flow rate":out("manning_discharge","Manning mean velocity times wetted area",lambda **v:manning(**v,kind="discharge"),approx=True)}),
 Model(r"open channel specific energy relative to the channel bed",{"g":unit("gravitational acceleration","m/s^2"),"h":unit("flow depth|water depth","m","meters"),"v":unit("mean velocity|mean speed","m/s")},{
 r"specific energy head(?: in meters)?":out("open_channel_specific_energy","specific energy relative to bed: depth+velocity head",specific,units=("m","meters"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
