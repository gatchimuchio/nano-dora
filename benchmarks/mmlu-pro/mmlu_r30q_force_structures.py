# SPDX-License-Identifier: Apache-2.0
"""Elastic beam deflection and stress laws under explicit support/load geometry."""
from mmlu_r30q_support import *

def beam(p,l,e,i,bc):
    positive(l,e,i);nonnegative(p)
    return p*l**3/(e*i*(3 if bc=="cantilever" else 48))

def torsion(t,j,r,l,g,quantity):
    positive(j,r,l,g);nonnegative(t)
    return t*r/j if quantity=="stress" else t*l/(g*j)

MODELS=(
 Model(r"linear elastic cantilever beam with a tip point load|linear elastic simply supported beam with a central point load",{"p":unit("point load|load","n","newtons"),"l":unit("span|length","m","meters"),"e":unit("young's modulus|elastic modulus","pa","pascals"),"i":unit("second moment of area|area moment of inertia","m^4","meters^4")},{
 # The support-specific context is split below.
 }),
)
MODELS=tuple(Model(ctx,MODELS[0].fields,{r"maximum (?:vertical )?deflection(?: in meters)?":out("beam_"+bc+"_deflection","Euler-Bernoulli small-deflection solution with stated support geometry",lambda bc=bc,**v:beam(**v,bc=bc),units=("m","meters"),approx=True)}) for ctx,bc in (
 (r"linear elastic cantilever beam with a tip point load","cantilever"),
 (r"linear elastic simply supported beam with a central point load","simply_supported"))) + (
 Model(r"linear elastic circular shaft under pure torsion",{"t":unit("torque","n m","nm","newton meters"),"j":unit("polar second moment|polar moment of inertia","m^4","meters^4"),"r":unit("outer radius|radius","m","meters"),"l":unit("length","m","meters"),"g":unit("shear modulus","pa","pascals")},{
 r"maximum shear stress(?: in pascals)?":out("torsion_stress","Saint-Venant torsion stress at outer radius T*r/J",lambda **v:torsion(**v,quantity="stress"),units=("pa","pascals")),
 r"(?:angle of twist|twist angle)(?: in radians)?":out("torsion_twist","uniform shaft angle of twist T*L/(G*J)",lambda **v:torsion(**v,quantity="angle"),units=("rad","radians"),approx=True)}),
)
def infer(question,choices):return infer_models(question,choices,MODELS)
