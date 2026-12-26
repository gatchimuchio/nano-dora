# SPDX-License-Identifier: Apache-2.0
"""Normal-incidence ideal finite diffraction grating resolving power and angles."""
from mmlu_r33q_support import *
def calc(d,l,n,m):
    positive(d,l);n=integer(n,1,10**7);m=integer(m,1,10000);s=m*l/d
    if s>=1:raise ValueError("nongrazing propagating order required")
    return s,math.degrees(math.asin(float(s))),m*n,l/(m*n),int(d/l)
MODELS=(model('normal incidence finite transmission grating with fully illuminated grooves in vacuum',{"d":scalar("groove spacing in nanometers"),"l":scalar("wavelength in nanometers"),"n":scalar("number of illuminated grooves"),"m":scalar("specified positive diffraction order")},'diffraction_resolving_power','Normal-incidence ideal finite diffraction grating resolving power and angles.',calc,
(('sine of diffraction angle', 'number', False), ('diffraction angle in degrees', 'number', True), ('rayleigh resolving power', 'number', False), ('minimum rayleigh wavelength separation in nanometers', 'number', False), ('largest kinematically allowed order including grazing', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
