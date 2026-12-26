# SPDX-License-Identifier: Apache-2.0
"""Borda Carnot irreversible loss and energy pressure recovery follow continuity across abrupt enlargement."""
from mmlu_r35q_support import *
def calc(a,b,v,rho,g):
    positive(a,b,v,rho,g)
    if b<=a:raise ValueError("enlargement only")
    u=v*a/b;h=(v-u)**2/(2*g);return a*v,u,h,rho*u*(v-u),rho*g*a*v*h
MODELS=(model('ideal horizontal incompressible sudden pipe enlargement with uniform mean velocities',{'a':scalar('upstream cross section square metres'),'b':scalar('downstream cross section square metres'),'v':scalar('upstream mean velocity metres per second'),'rho':scalar('liquid density kilograms per cubic metre'),'g':scalar('gravitational acceleration metres per second squared')},'sudden_pipe_enlargement','Borda Carnot irreversible loss and energy pressure recovery follow continuity across abrupt enlargement.',calc,
(('volume flow cubic metres per second', 'number', False), ('downstream mean velocity metres per second', 'number', False), ('irreversible head loss metres', 'number', False), ('static pressure recovery pascals', 'number', False), ('dissipated hydraulic power watts', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
