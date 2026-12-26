# SPDX-License-Identifier: Apache-2.0
"""Ideal elastic column stability and specified engineering fatigue relations."""
from mmlu_r31q_support import *
def buckling(e,i,l,k,mode):
    positive(e,i,l,k);p=math.pi**2*float(e*i/(k*l)**2)
    return p
def goodman(a,m,se,su):
    nonnegative(a,m);positive(se,su)
    if not a and not m:raise ValueError("zero stress")
    return 1/(a/se+m/su)
def soderberg(a,m,se,sy):
    nonnegative(a,m);positive(se,sy)
    if not a and not m:raise ValueError("zero stress")
    return 1/(a/se+m/sy)
def fracture(k,s,y,mode):
    positive(k,s,y)
    a=float(k/(y*s))**2/math.pi
    return a
MODELS=(
 Model(r"ideal slender elastic column governed by euler buckling",{"e":unit("young's modulus","pa"),"i":unit("second moment of area","m^4"),"l":unit("column length","m"),"k":scalar("effective length factor")},{
 r"critical buckling load in newtons":out("euler_buckling","pi^2 E I/(K L)^2 for ideal elastic column",lambda **v:buckling(**v,mode="load"),units=("n","newtons"),approx=True)}),
 Model(r"linear modified goodman fatigue criterion for tensile mean stress",{"a":unit("alternating stress","mpa"),"m":unit("mean stress","mpa"),"se":unit("endurance strength|endurance limit","mpa"),"su":unit("ultimate tensile strength","mpa")},{
 r"fatigue safety factor":out("goodman_safety","reciprocal of alternating stress/endurance + mean stress/ultimate strength",goodman)}),
 Model(r"linear soderberg fatigue criterion for tensile mean stress",{"a":unit("alternating stress","mpa"),"m":unit("mean stress","mpa"),"se":unit("endurance strength|endurance limit","mpa"),"sy":unit("yield strength","mpa")},{
 r"fatigue safety factor":out("soderberg_safety","reciprocal of alternating stress/endurance + mean stress/yield strength",soderberg)}),
 Model(r"ideal linear elastic mode i crack with specified geometric correction",{"k":unit("fracture toughness","mpa sqrt(m)"),"s":unit("remote tensile stress","mpa"),"y":scalar("geometry factor")},{
 r"critical crack half-length in meters":out("fracture_critical_crack","solve Kc=Y sigma sqrt(pi a)",lambda **v:fracture(**v,mode="length"),units=("m","meters"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
