# SPDX-License-Identifier: Apache-2.0
"""Plane stress principal values, Mohr circle, equivalent stress."""
from mmlu_r30q_support import *
def principal(x,y,t,kind):
    center=(x+y)/2;radius=math.sqrt(float(((x-y)/2)**2+t*t))
    if kind=="max":return float(center)+radius
    if kind=="min":return float(center)-radius
    if kind=="shear":return radius
    if kind=="mises":return math.sqrt(float(x*x-x*y+y*y+3*t*t))
    if x==y and t==0:raise ValueError("principal angle undefined")
    return math.degrees(math.atan2(float(2*t),float(x-y)))/2
def field(f):return scalar(f,(("pa",F(1)),("mpa",F(10**6)),("kpa",F(1000))),True)
MODELS=(Model(r"plane stress state with tensile normal stress positive",{"x":field("x normal stress|sigma x"),"y":field("y normal stress|sigma y"),"t":field("xy shear stress|tau xy")},{
 target:out("plane_stress_"+k,"Mohr circle principal values or plane-stress invariant from signed components",lambda k=k,**v:principal(**v,kind=k)/10**6,units=("mpa",),approx=True)
 for target,k in ((r"major in-plane principal stress in mpa","max"),(r"minor in-plane principal stress in mpa","min"),(r"maximum in-plane shear stress in mpa","shear"),(r"von mises equivalent stress in mpa","mises"))} | {
 r"major principal normal direction in degrees from x":out("plane_stress_angle","half polar angle atan2(2*txy,sx-sy)",lambda **v:principal(**v,kind="angle"),units=("degrees",),approx=True)}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
