# SPDX-License-Identifier: Apache-2.0
"""Integrate the gravity-viscosity velocity parabola under no-slip wall and zero free-surface shear."""
from mmlu_r34q_support import *
def calc(h,rho,g,mu,y):
    positive(h,rho,g,mu)
    if not 0<=y<=h:raise ValueError("evaluation position")
    k=rho*g/mu;u=k*(h*y-y*y/2);surf=k*h*h/2;mean=k*h*h/3
    return u,surf,mean,h*mean,rho*g*h,rho*g*(h-y)
MODELS=(model('ideal fully developed gravity driven laminar liquid film on vertical smooth wall with shear free surface',{'h':scalar('film thickness'),'rho':scalar('liquid density'),'g':scalar('gravitational acceleration'),'mu':scalar('dynamic viscosity'),'y':scalar('evaluation distance from wall')},'vertical_viscous_film','Integrate the gravity-viscosity velocity parabola under no-slip wall and zero free-surface shear.',calc,
(('velocity at evaluation distance', 'number', False), ('free surface velocity', 'number', False), ('average film velocity', 'number', False), ('volume flux per unit width', 'number', False), ('wall shear magnitude', 'number', False), ('shear magnitude at evaluation position', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
