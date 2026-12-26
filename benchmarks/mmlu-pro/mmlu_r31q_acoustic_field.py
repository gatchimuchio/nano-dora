# SPDX-License-Identifier: Apache-2.0
"""Acoustic absorption/reverberation and incoherent intensity addition."""
from mmlu_r31q_support import *
def absorption(a,e):
    matching(a,e);nonnegative(*a);probability(*e);v=dot(a,e);positive(v);return v
def sabine(a,e,v,k,mode):
    positive(v,k);s=absorption(a,e)
    return s if mode=="area" else F(v)*k/s
def db_sum(d):
    if len(d)>100 or any(abs(x)>200 for x in d):raise ValueError("bounded levels")
    return 10*math.log10(sum(10**(float(x)/10) for x in d))
def spherical(p,r,r0,mode):
    positive(p,r,r0)
    if mode=="intensity":return float(p)/(4*math.pi*float(r)**2)
    return 20*math.log10(float(r0/r))
MODELS=(
 Model(r"diffuse room acoustics model using sabine reverberation",{"a":vec("boundary areas in square meters"),"e":vec("boundary absorption coefficients"),"v":unit("room volume","m^3"),"k":scalar("sabine constant in seconds per meter")},{
 r"equivalent absorption area in square meters":out("room_absorption_area","sum surface areas weighted by their absorption coefficients",lambda **v:sabine(**v,mode="area")),
 r"rt60 reverberation decay time":out("sabine_rt60","Sabine constant times volume divided by absorption area",lambda **v:sabine(**v,mode="time"),units=("s","seconds"))}),
 Model(r"mutually incoherent sources with sound intensity levels relative to the same reference",{"d":vec("sound intensity levels in decibels")},{
 r"combined sound intensity level":out("incoherent_decibel_sum","convert decibel levels to linear intensity ratios, sum, log-transform",db_sum,units=("db","decibels"),approx=True)}),
 Model(r"ideal isotropic sound source in free field without attenuation",{"p":unit("acoustic power","w"),"r":unit("target distance","m"),"r0":unit("reference distance","m")},{
 r"sound intensity in watts per square meter at target distance":out("point_sound_intensity","total radiated power divided by sphere area",lambda **v:spherical(**v,mode="intensity"),approx=True),
 r"sound intensity level change from reference to target distance":out("inverse_square_sound_level","20 log10(reference radius/target radius)",lambda **v:spherical(**v,mode="level"),units=("db","decibels"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
