# SPDX-License-Identifier: Apache-2.0
"""Linear single degree vibration isolation with viscous damping."""
from mmlu_r32q_support import *
def iso(r,z):
    nonnegative(r,z)
    d=(1-r*r)**2+(2*z*r)**2;positive(d)
    return sqrt(1/d),sqrt((1+(2*z*r)**2)/d),sqrt((1-r*r)**2/d),sqrt((2*z*r)**2/d)
MODELS=(model(r"linear viscously damped single-degree-of-freedom oscillator in harmonic steady state",{"r":scalar("frequency ratio"),"z":scalar("viscous damping ratio")},"mechanical_isolation","Normalized harmonic impedance gives amplification and base/displacement transmissibility.",iso,(
("force-excitation displacement amplification relative to static deflection","number",True),("base-excitation absolute displacement transmissibility","number",True),("absolute cosine of phase lag for force excitation","number",True),("absolute sine of phase lag for force excitation","number",True))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
