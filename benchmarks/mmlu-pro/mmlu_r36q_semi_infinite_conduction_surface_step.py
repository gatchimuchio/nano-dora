# SPDX-License-Identifier: Apache-2.0
"""Use error-function transient diffusion law, surface heat flux scaling and integrated heat."""
from mmlu_r36q_support import *
def calc(Ti,Ts,k,a,t,x):
    positive(Ti,Ts,k,a,t);nonnegative(x);d=Ts-Ti;eta=x/(2*sqrt(a*t))
    return eta,Ts+(Ti-Ts)*math.erf(float(eta)),k*d/math.sqrt(float(math.pi*a*t)),2*k*d*math.sqrt(float(t/(math.pi*a)))
MODELS=(model('semi infinite homogeneous solid initially uniform temperature suddenly held at constant surface temperature',{'Ti':scalar('initial temperature kelvin'),'Ts':scalar('fixed surface temperature kelvin'),'k':scalar('conductivity watts per meter kelvin'),'a':scalar('thermal diffusivity square meters per second'),'t':scalar('elapsed seconds positive'),'x':scalar('depth from surface meters')},'semi_infinite_conduction_surface_step','Use error-function transient diffusion law, surface heat flux scaling and integrated heat.',calc,
(('similarity variable', 'number', False), ('local temperature kelvin', 'number', True), ('surface heat flux into solid watts per square meter', 'number', True), ('heat transfer per unit surface area joules per square meter', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
