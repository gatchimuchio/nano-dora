# SPDX-License-Identifier: Apache-2.0
"""Cubic crystal geometry and elementary ideal composite mixture laws."""
from mmlu_r31q_support import *
def spacing(a,h,k,l):
    positive(a);h,k,l=(integer(x,-100,100) for x in (h,k,l))
    if not any((h,k,l)):raise ValueError("nonzero Miller indices")
    return a/sqrt(F(h*h+k*k+l*l))
def density(a,z,m,n):
    positive(a,m,n);z=integer(z,1,1000)
    return z*m/(100*n*a**3)
def mix(v,e,mode):
    matching(v,e);total_prob(v);positive(*e)
    return dot(v,e) if mode=="parallel" else 1/sum(x/y for x,y in zip(v,e))
def massfraction(v,d,i):
    matching(v,d);total_prob(v);positive(*d);i=integer(i,1,len(v))-1
    return v[i]*d[i]/dot(v,d)
MODELS=(
 Model(r"cubic crystal with given lattice parameter and miller indices",{"a":scalar("lattice parameter in nanometers"),"h":scalar("miller h"),"k":scalar("miller k"),"l":scalar("miller l")},{
 r"interplanar spacing in nanometers":out("cubic_plane_spacing","a/sqrt(h^2+k^2+l^2)",spacing,units=("nanometers",),approx=True)}),
 Model(r"cubic crystal density with cell mass computed from molar mass",{"a":scalar("cell edge in nanometers"),"z":scalar("formula units per cell"),"m":scalar("molar mass in grams per mole"),"n":scalar(r"avogadro constant in units of 10\^23 per mole")},{
 r"theoretical density in grams per cubic centimeter":out("cubic_cell_density","Z M/(100 Nscaled a_nm^3) after converting nanometer volume to cubic centimeters",density)}),
 Model(r"ideal multiphase composite with prescribed phase volume fractions and moduli",{"v":vec("phase volume fractions"),"e":vec("phase young moduli in gigapascals")},{
 r"voigt isostrain modulus in gigapascals":out("voigt_composite_modulus","arithmetic weighted sum by volume",lambda **v:mix(**v,mode="parallel"),units=("gigapascals",)),
 r"reuss isostress modulus in gigapascals":out("reuss_composite_modulus","inverse of volume-weighted reciprocal moduli",lambda **v:mix(**v,mode="series"),units=("gigapascals",))}),
 Model(r"composite phase mass fractions from volume fractions and densities",{"v":vec("phase volume fractions"),"d":vec("phase densities in common units"),"i":scalar("target phase index starting at one")},{
 r"target phase mass fraction":out("composite_mass_fraction","target volume fraction times density divided by mixture density",massfraction,"rate")})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
