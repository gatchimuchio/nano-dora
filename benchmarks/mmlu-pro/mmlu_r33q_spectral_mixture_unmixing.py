# SPDX-License-Identifier: Apache-2.0
"""Abstract dual-wavelength absorption linear inverse problem."""
from mmlu_r33q_support import *
def calc(e,l,a):
    square(e);positive(l);nonnegative(*a,*(x for row in e for x in row))
    if len(e)!=2 or len(a)!=2:raise ValueError("two components")
    c=solve_linear(e,tuple(v/l for v in a));nonnegative(*c);positive(sum(c))
    return c,sum(c),l*e[0][0]*c[0],l*e[1][1]*c[1],c[0]/sum(c)
MODELS=(model('theoretical two component additive beer lambert absorbance model at two wavelengths with coefficient rows corresponding to wavelengths',{"e":mat("absorption coefficient matrix"),"l":scalar("common path length"),"a":vec("absorbance vector")},'spectral_mixture_unmixing','Abstract dual-wavelength absorption linear inverse problem.',calc,
(('component concentration vector', 'vector', False), ('sum of concentrations', 'number', False), ('first component contribution to first wavelength absorbance', 'number', False), ('second component contribution to second wavelength absorbance', 'number', False), ('first component mole fraction among modeled components', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
