# SPDX-License-Identifier: Apache-2.0
"""Compute hydraulic radius, velocity, discharge and Froude number under specified slope and roughness."""
from mmlu_r36q_support import *
def calc(b,y,n,S,g):
    positive(b,y,n,S,g);A=b*y;P=b+2*y;r=A/P;v=float(r)**(2/3)*sqrt(S)/n
    return A,P,r,v,A*v,v/sqrt(g*y)
MODELS=(model('steady uniform open channel flow in rectangular prismatic channel using manning relation in si units',{'b':scalar('channel width meters'),'y':scalar('normal flow depth meters'),'n':scalar('manning roughness coefficient in si units'),'S':scalar('positive bed slope'),'g':scalar('gravitational acceleration meters per second squared')},'manning_rectangular_channel_discharge','Compute hydraulic radius, velocity, discharge and Froude number under specified slope and roughness.',calc,
(('wetted cross section area square meters', 'number', False), ('wetted perimeter meters', 'number', False), ('hydraulic radius meters', 'number', False), ('mean velocity meters per second', 'number', True), ('volumetric discharge cubic meters per second', 'number', True), ('froude number', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
