# SPDX-License-Identifier: Apache-2.0
"""Derive the critical radius k/h and compare existing radius to insulation resistance trend."""
from mmlu_r36q_support import *
def calc(k,h,r):
    positive(k,h,r);c=k/h
    return c,c-r,c/r,"heat transfer initially increases" if r<c else "heat transfer decreases for added insulation"
MODELS=(model('critical thermal insulation radius of circular cylinder with constant conductivity and external convection coefficient',{'k':scalar('insulation conductivity watts per meter kelvin'),'h':scalar('external convection coefficient watts per square meter kelvin'),'r':scalar('existing outer cylindrical radius meters')},'critical_cylinder_insulation_radius','Derive the critical radius k/h and compare existing radius to insulation resistance trend.',calc,
(('critical insulation radius meters', 'number', False), ('critical radius minus current radius meters', 'number', False), ('critical radius to current radius ratio', 'number', False), ('effect of added insulation with fixed interior and ambient temperatures', 'label', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
