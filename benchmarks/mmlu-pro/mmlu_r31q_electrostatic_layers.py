# SPDX-License-Identifier: Apache-2.0
"""Planar dielectric stack capacitance and constant-charge/voltage changes."""
from mmlu_r31q_support import *
def cap(a,d,k):
    matching(d,k);positive(a,*d,*k)
    return a/sum(x/y for x,y in zip(d,k))
def stack(a,d,k,v,mode):
    c=cap(a,d,k)
    if mode=="C":return c
    q=c*v
    if mode=="Q":return q
    if mode=="U":return q*v/2
    return tuple(q*x/(a*y) for x,y in zip(d,k))
def fill(c,v,k,mode):
    positive(c,k);nonnegative(v)
    if mode=="voltage":return v/k
    if mode=="energy_q":return c*v*v/(2*k)
    if mode=="energy_v":return k*c*v*v/2
    return k*c*v
MODELS=(
 Model(r"parallel plate capacitor with uniform-area dielectric layers stacked in field direction and negligible fringing",{"a":unit("plate area","m^2"),"d":vec("layer thicknesses in meters"),"k":vec("layer absolute permittivities in farads per meter"),"v":unit("applied voltage","v")},{
 r"equivalent capacitance in farads":out("layer_series_capacitance","area divided by sum thickness/absolute permittivity",lambda **v:stack(**v,mode="C"),units=("farads",)),
 r"plate charge in coulombs":out("layer_charge","equivalent stack capacitance times applied voltage",lambda **v:stack(**v,mode="Q"),units=("coulombs",)),
 r"electrostatic energy in joules":out("layer_energy","equivalent capacitance times voltage squared over two",lambda **v:stack(**v,mode="U"),units=("joules",)),
 r"individual layer voltage drops in field direction":out("layer_voltage_vector","common displacement charge per area times thickness/permittivity",lambda **v:stack(**v,mode="drops"),"vector")}),
 Model(r"ideal disconnected capacitor fully filled afterward with a linear dielectric",{"c":unit("initial capacitance","f"),"v":unit("initial voltage magnitude","v"),"k":scalar("dielectric relative permittivity")},{
 r"final voltage magnitude":out("dielectric_fixed_charge_voltage","charge fixed; capacitance scales by dielectric constant",lambda **v:fill(**v,mode="voltage"),units=("v","volts")),
 r"final stored energy":out("dielectric_fixed_charge_energy","Q^2/(2kC) with initial Q=C V",lambda **v:fill(**v,mode="energy_q"),units=("j","joules"))}),
 Model(r"ideal capacitor held at constant voltage and fully filled afterward with a linear dielectric",{"c":unit("initial capacitance","f"),"v":unit("voltage magnitude","v"),"k":scalar("dielectric relative permittivity")},{
 r"final stored energy":out("dielectric_fixed_voltage_energy","k C V^2/2 at fixed source voltage",lambda **v:fill(**v,mode="energy_v"),units=("j","joules")),
 r"final charge magnitude":out("dielectric_fixed_voltage_charge","k C V",lambda **v:fill(**v,mode="charge"),units=("coulombs",))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
