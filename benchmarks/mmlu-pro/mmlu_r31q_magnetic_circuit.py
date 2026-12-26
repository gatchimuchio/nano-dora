# SPDX-License-Identifier: Apache-2.0
"""Linear magnetic circuit reluctance, flux, inductance and energy."""
from mmlu_r31q_support import *
def values(l,a,u,n,i,mode):
    matching(l,a,u);positive(*l,*a,*u);n=integer(n,1,100000)
    nonnegative(i);r=sum(x/(y*z) for x,y,z in zip(l,a,u))
    flux=n*i/r;ind=n*n/r
    if mode=="R":return r
    if mode=="flux":return flux
    if mode=="ind":return ind
    if mode=="energy":return ind*i*i/2
    return tuple(flux/x for x in a)
def ideal_transformer(n1,n2,v,i,mode):
    n1=integer(n1,1,100000);n2=integer(n2,1,100000);nonnegative(v,i)
    return n2*v/n1 if mode=="voltage" else n1*i/n2
MODELS=(
 Model(r"linear series magnetic circuit with uniform flux and negligible leakage and fringing",{"l":vec("segment lengths in meters"),"a":vec("segment areas in square meters"),"u":vec("segment absolute permeabilities in henries per meter"),"n":scalar("coil turns"),"i":unit("coil current","a")},{
 r"total magnetic reluctance":out("magnetic_reluctance","sum segment length/(permeability*area)",lambda **v:values(**v,mode="R")),
 r"magnetic flux in webers":out("magnetic_circuit_flux","magnetomotive force N I divided by series reluctance",lambda **v:values(**v,mode="flux"),units=("webers",)),
 r"coil inductance in henries":out("magnetic_inductance","N^2 divided by reluctance for a linear core",lambda **v:values(**v,mode="ind"),units=("henries",)),
 r"stored magnetic field energy":out("magnetic_stored_energy","one half L I^2 for linear circuit",lambda **v:values(**v,mode="energy"),units=("j","joules")),
 r"segment flux densities in tesla":out("magnetic_flux_density_vector","common series flux divided by area of each segment",lambda **v:values(**v,mode="B"),"vector")}),
 Model(r"lossless ideal transformer with primary measurements and no magnetizing current",{"n1":scalar("primary turns"),"n2":scalar("secondary turns"),"v":unit("primary rms voltage","v"),"i":unit("primary rms current","a")},{
 r"secondary rms voltage":out("ideal_transformer_secondary_voltage","voltage ratio equals secondary-to-primary turns ratio",lambda **v:ideal_transformer(**v,mode="voltage"),units=("v","volts")),
 r"secondary rms current":out("ideal_transformer_secondary_current","conservation of ideal apparent power gives inverse turns ratio",lambda **v:ideal_transformer(**v,mode="current"),units=("a","amperes"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
