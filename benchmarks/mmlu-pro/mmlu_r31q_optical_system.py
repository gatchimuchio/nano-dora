# SPDX-License-Identifier: Apache-2.0
"""Sequential polarization and spectrally specified interference models."""
from mmlu_r31q_support import *
def polar(i,a,mode):
    nonnegative(i)
    if len(a)<1 or any(abs(x)>360 for x in a):raise ValueError("bounded axes")
    if mode=="unpolarized":v=float(i)/2
    else:v=float(i)
    for x,y in zip(a,a[1:]):v*=math.cos(math.radians(float(y-x)))**2
    return v
def bragg(n,l,d,mode):
    n=integer(n,1,1000);positive(l,d)
    x=n*l/(2*d)
    if x>1:raise ValueError("order absent")
    a=math.degrees(math.asin(float(x)))
    return a if mode=="angle" else 2*a
def michelson(n,l):
    n=integer(n,0,1000000);positive(l)
    return n*l/2
def sphere_angular(d,r,mode):
    positive(d,r)
    if r<d/2:raise ValueError("external observation")
    th=2*math.asin(float(d/(2*r)))
    return math.degrees(th) if mode=="degrees" else th
MODELS=(
 Model(r"ideal sequential linear polarizers with initially unpolarized light",{"i":scalar("incident irradiance"),"a":vec("polarizer axis angles in degrees in traversal order")},{
 r"transmitted irradiance":out("malus_multiple_unpolarized","first polarizer transmits half; each subsequent polarizer contributes cos^2 of relative angle",lambda **v:polar(**v,mode="unpolarized"),approx=True)}),
 Model(r"ideal sequential linear polarizers with incident polarization aligned to first axis",{"i":scalar("incident irradiance"),"a":vec("polarizer axis angles in degrees in traversal order")},{
 r"transmitted irradiance":out("malus_multiple_aligned","multiply cos^2 factors for changes in successive transmission axes",lambda **v:polar(**v,mode="aligned"),approx=True)}),
 Model(r"bragg diffraction from parallel planes at specified order",{"n":scalar("diffraction order"),"l":scalar("wavelength in nanometers"),"d":scalar("plane spacing in nanometers")},{
 r"glancing bragg angle in degrees":out("bragg_angle","arcsin(order*wavelength/(2*plane spacing))",lambda **v:bragg(**v,mode="angle"),units=("degrees",),approx=True),
 r"detector scattering angle in degrees":out("bragg_twotheta","scattering angle equals twice glancing Bragg angle",lambda **v:bragg(**v,mode="detector"),units=("degrees",),approx=True)}),
 Model(r"michelson interferometer in vacuum with a single translating mirror",{"n":scalar("fringes passing reference point|counted fringes"),"l":scalar("wavelength in nanometers")},{
 r"mirror displacement in nanometers":out("michelson_displacement","round-trip optical path changes by two times mirror translation",michelson,units=("nanometers",))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
