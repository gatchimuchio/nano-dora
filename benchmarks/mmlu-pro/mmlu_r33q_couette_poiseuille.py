# SPDX-License-Identifier: Apache-2.0
"""Plane viscous laminar Couette-Poiseuille velocity and shear."""
from mmlu_r33q_support import *
def calc(h,u,g,mu,y):
    positive(h,mu)
    if not 0<=y<=h:raise ValueError("position inside gap")
    v=u*y/h+g*y*(h-y)/(2*mu);avg=u/2+g*h*h/(12*mu)
    return v,avg,h*avg,mu*u/h+g*h/2,mu*u/h-g*h/2
MODELS=(model('steady laminar combined couette poiseuille flow with stationary lower plate and signed pressure driving gradient',{"h":scalar("plate gap"),"u":scalar("upper plate velocity"),"g":scalar("negative longitudinal pressure gradient"),"mu":scalar("dynamic viscosity"),"y":scalar("height above lower plate")},'couette_poiseuille','Plane viscous laminar Couette-Poiseuille velocity and shear.',calc,
(('fluid velocity at specified height', 'number', False), ('mean fluid velocity', 'number', False), ('volume flow per unit width', 'number', False), ('fluid shear stress component at lower plate', 'number', False), ('fluid shear stress component at upper plate', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
