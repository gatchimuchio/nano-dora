# SPDX-License-Identifier: Apache-2.0
"""Gray-body enclosure net exchange with explicit Stefan-Boltzmann constant."""
from mmlu_r31q_support import *
def gray(e,s,a,h,c):
    positive(s,a,h,c);positive(e);probability(e)
    return e*s*a*(h**4-c**4)
def plates(e1,e2,s,a,h,c):
    positive(e1,e2,s,a,h,c);probability(e1,e2)
    return s*a*(h**4-c**4)/(1/e1+1/e2-1)
def peak(b,t):
    positive(b,t);return b/t
MODELS=(
 Model(r"small diffuse gray surface entirely surrounded by a black isothermal enclosure",{"e":rate("emissivity"),"s":scalar("stefan-boltzmann constant in watts per square meter per kelvin to fourth"),"a":unit("surface area","m^2"),"h":unit("surface temperature","k"),"c":unit("enclosure temperature","k")},{
 r"signed net outward thermal radiation power":out("gray_enclosure_flux","epsilon sigma A(Tsurface^4-Tenclosure^4)",gray,units=("w","watts"))}),
 Model(r"two large parallel diffuse gray plates with unit view factor",{"e1":rate("first plate emissivity"),"e2":rate("second plate emissivity"),"s":scalar("stefan-boltzmann constant in watts per square meter per kelvin to fourth"),"a":unit("plate area","m^2"),"h":unit("first plate temperature","k"),"c":unit("second plate temperature","k")},{
 r"signed net radiation power from first to second plate":out("gray_parallel_plate_exchange","sigma A(T1^4-T2^4)/(1/e1+1/e2-1)",plates,units=("w","watts"))}),
 Model(r"wien displacement relation for a blackbody spectrum per unit wavelength",{"b":scalar("displacement constant in micrometer kelvin"),"t":unit("absolute temperature","k")},{
 r"peak wavelength in micrometers":out("wien_peak","wavelength maximum equals Wien constant divided by absolute temperature",peak,units=("micrometers",))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
