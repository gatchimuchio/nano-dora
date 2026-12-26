# SPDX-License-Identifier: Apache-2.0
"""Compute Bragg diffraction sine, angle, and largest physically possible order."""
from mmlu_r36q_support import *
def calc(d,l,n):
    positive(d,l);m=int(2*d/l);n=integer(n,1,m)
    if m<1:raise ValueError("no possible reflection")
    x=n*l/(2*d);return x,math.degrees(math.asin(float(x))),2*math.degrees(math.asin(float(x))),m
MODELS=(model('bragg diffraction with first and higher integer orders for fixed wavelength and plane spacing',{'d':scalar('lattice plane spacing'),'l':scalar('incident wavelength'),'n':scalar('diffraction order')},'bragg_plane_spacing_order','Compute Bragg diffraction sine, angle, and largest physically possible order.',calc,
(('sine of bragg angle', 'number', False), ('bragg angle degrees', 'number', True), ('scattering angle degrees', 'number', True), ('maximum physically possible positive order', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
