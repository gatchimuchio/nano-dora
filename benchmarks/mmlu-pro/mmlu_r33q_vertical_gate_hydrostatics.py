# SPDX-License-Identifier: Apache-2.0
"""Pressure resultant and moments on a submerged vertical rectangular gate."""
from mmlu_r33q_support import *
def calc(b,h,d,r,g):
    positive(b,h,r,g);nonnegative(d);A=b*h;y=d+h/2;I=b*h**3/12;F0=r*g*A*y;cp=y+I/(A*y)
    return F0,y,cp,F0*cp,F0*(cp-d)
MODELS=(model('vertical rectangular gate under static liquid with free surface at zero gauge pressure',{"b":scalar("gate width"),"h":scalar("gate height"),"d":scalar("top edge depth"),"r":scalar("fluid density"),"g":scalar("gravitational acceleration")},'vertical_gate_hydrostatics','Pressure resultant and moments on a submerged vertical rectangular gate.',calc,
(('hydrostatic resultant force', 'number', False), ('centroid depth below surface', 'number', False), ('center of pressure depth below surface', 'number', False), ('resultant moment about free surface axis', 'number', False), ('resultant moment about top edge', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
