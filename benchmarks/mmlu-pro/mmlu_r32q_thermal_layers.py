# SPDX-License-Identifier: Apache-2.0
"""Steady one-dimensional conductive and contact thermal resistance layers."""
from mmlu_r32q_support import *
def layers(L,k,r,T1,T2,A):
    matching(L,k);positive(*L,*k,A);nonnegative(*r)
    if len(r)!=len(L)-1:raise ValueError("one contact per interface")
    R=sum(x/y for x,y in zip(L,k))+sum(r);positive(R)
    q=(T1-T2)/R
    tm=T1;sup=[]
    for j,(l,h) in enumerate(zip(L,k)):
        tm-=q*l/h;sup.append(tm)
        if j<len(r):tm-=q*r[j];sup.append(tm)
    return R,q,q*A,tuple(sup),1/R
MODELS=(model(r"steady one-dimensional planar wall conduction with specified area-specific contact resistances and constant conductivities in consistent units",{"L":vec("layer thicknesses"),"k":vec("layer conductivities"),"r":vec("internal contact resistances per area"),"T1":scalar("first surface temperature"),"T2":scalar("last surface temperature"),"A":scalar("wall area")},"thermal_layers","Series per-area resistances; interface temperature drops by heat flux times local resistance.",layers,(
("total thermal resistance per area","number",False),("signed heat flux from first to last surface","number",False),("signed heat transfer rate","number",False),("temperatures after each layer and contact vector","vector",False),("overall conductance per area","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
