# SPDX-License-Identifier: Apache-2.0
"""Special-relativistic radial receding source Doppler and redshift quantities."""
from mmlu_r33q_support import *
def calc(b,f):
    nonnegative(b);positive(1-b,f);r=sqrt((1+b)/(1-b))
    return r,1/r,r-1,f/r,r/f
MODELS=(model('special relativistic longitudinal doppler effect from inertially receding monochromatic source in vacuum',{"b":rate("recession speed as fraction of light speed"),"f":scalar("emitted frequency in hertz")},'radial_relativistic_doppler','Special-relativistic radial receding source Doppler and redshift quantities.',calc,
(('observed wavelength divided by emitted wavelength', 'number', False), ('observed frequency divided by emitted frequency', 'number', False), ('redshift parameter', 'number', False), ('observed frequency in hertz', 'number', False), ('observed period in seconds', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
