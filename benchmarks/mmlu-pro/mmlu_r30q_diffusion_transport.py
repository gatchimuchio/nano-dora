# SPDX-License-Identifier: Apache-2.0
"""Diffusive flux, osmotic pressure and membrane transport."""
from mmlu_r30q_support import *

def flux(d,c1,c2,l,area,kind):
    positive(l,d,area);nonnegative(c1,c2)
    # positive from side 1 to side 2
    v=d*(c1-c2)/l
    return v if kind=="flux" else v*area

def osm(i,c,t):
    positive(i,t);nonnegative(c)
    return F(8314462618,1000000000)*i*c*t

def michael(v,k,s):
    positive(v,k);nonnegative(s)
    return v*s/(k+s)

MODELS=(
 Model(r"steady one-dimensional planar diffusion from side 1 to side 2",{"d":unit("diffusivity|diffusion coefficient","m^2/s"),"c1":unit("side 1 concentration|concentration at side 1","mol/m^3"),"c2":unit("side 2 concentration|concentration at side 2","mol/m^3"),"l":unit("thickness","m","meters"),"area":unit("cross-sectional area|area","m^2")},{
 r"molar flux in the stated direction(?: in mol/m\^2/s)?":out("fick_planar_flux","Fick steady-state flux D*(C1-C2)/L",lambda **v:flux(**v,kind="flux"),units=("mol/m^2/s",)),
 r"molar transfer rate in the stated direction(?: in mol/s)?":out("fick_planar_rate","multiply steady Fick flux by cross-sectional area",lambda **v:flux(**v,kind="rate"),units=("mol/s",))}),
 Model(r"ideal dilute solution for van't hoff osmotic pressure",{"i":scalar("van't hoff factor"),"c":unit("solute concentration|molar concentration","mol/m^3"),"t":unit("absolute temperature|temperature","k","kelvin")},{
 r"osmotic pressure(?: in pascals)?":out("osmotic_ideal","ideal van't Hoff law pi=i*c*R*T; R in SI",osm,units=("pa","pascals"),approx=True)}),
 Model(r"(?:simple )?michaelis-menten enzyme model|enzyme under michaelis-menten kinetics",{"v":scalar("maximum rate|vmax"),"k":scalar("michaelis constant|km"),"s":scalar("substrate concentration")},{
 r"reaction rate|initial reaction rate":out("enzyme_mm_rate","Michaelis-Menten initial velocity Vmax[S]/(Km+[S])",michael)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
