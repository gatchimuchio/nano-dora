# SPDX-License-Identifier: Apache-2.0
"""Nernst thermodynamic relations for a balanced cell reaction."""
from mmlu_r31q_support import *
def electro(e,n,t,q,rg,f):
    integer(n,1,100);positive(t,q,rg,f)
    ecell=float(e)-float(rg*t/(n*f))*math.log(float(q))
    standard_g=-n*f*e;g=-float(n*f)*ecell
    logk=float(n*f*e/(rg*t))/math.log(10)
    return ecell,standard_g,g,logk
MODELS=(Model(r"ideal electrochemical cell at known temperature and reaction quotient using supplied constants",{
"e":unit("standard cell potential","v","volts"),"n":scalar("number of electrons transferred per reaction"),"t":unit("absolute temperature","k"),"q":scalar("dimensionless reaction quotient"),"rg":scalar("gas constant in joules per mole kelvin"),"f":scalar("faraday constant in coulombs per mole")},{
q:out("nernst_thermo_"+str(i),"Nernst equation and relation between Gibbs energy, cell potential and equilibrium constant.",lambda i=i,**k:electro(**k)[i],units=units,approx=True) for i,(q,units) in enumerate((("cell potential",("v","volts")),("standard reaction gibbs energy in joules per mole",()),("reaction gibbs energy in joules per mole",()),("base ten logarithm of equilibrium constant",())))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
