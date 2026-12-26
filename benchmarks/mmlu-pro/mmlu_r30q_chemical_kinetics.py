# SPDX-License-Identifier: Apache-2.0
"""Thermodynamic/kinetic quantitative educational relations."""
from mmlu_r30q_support import *
R=8.314462618
def arr(e,t1,t2,k,what):
    positive(t1,t2,k);nonnegative(e)
    exponent=float(e)/R*(1/float(t1)-1/float(t2))
    if abs(exponent)>100:raise ValueError("bounded scale")
    v=math.exp(exponent)
    return v if what=="ratio" else float(k)*v

def nernst(E,T,n,Q):
    positive(T,n,Q)
    n=integer(n,1,100)
    return float(E)-R*float(T)/(n*96485.33212)*math.log(float(Q))

def delta(H,S,T,kind):
    positive(T)
    g=H-T*S
    if kind=="g":return g
    a=-float(g)/(R*float(T))
    if abs(a)>100:raise ValueError("bounded equilibrium constant")
    return math.exp(a)

MODELS=(
 Model(r"arrhenius kinetics with temperature-independent pre-exponential factor",{"e":unit("activation energy","j/mol"),"t1":unit("initial temperature","k","kelvin"),"t2":unit("final temperature","k","kelvin"),"k":scalar("initial rate constant")},{
 r"ratio of final to initial rate constants":out("arrhenius_rate_ratio","Arrhenius cancellation of common pre-exponential factor",lambda **v:arr(**v,what="ratio"),approx=True),
 r"final rate constant":out("arrhenius_new_rate","multiply old rate constant by exact Arrhenius temperature ratio",lambda **v:arr(**v,what="value"),approx=True)}),
 Model(r"reversible electrochemical cell using the nernst equation",{"E":unit("standard cell potential","v","volts"),"T":unit("temperature","k","kelvin"),"n":scalar("electrons transferred per reaction"),"Q":scalar("dimensionless reaction quotient|reaction quotient")},{
 r"cell potential(?: in volts)?":out("nernst_activity_potential","E=Estandard-RT ln(Q)/(nF)",nernst,units=("v","volts"),approx=True)}),
 Model(r"standard reaction thermodynamics with temperature-independent enthalpy and entropy",{"H":unit("standard reaction enthalpy","j/mol"),"S":unit("standard reaction entropy","j/mol/k"),"T":unit("absolute temperature|temperature","k","kelvin")},{
 r"standard gibbs free energy change(?: in joules per mole)?":out("reaction_gibbs_enthalpy_entropy","standard reaction Gibbs energy equals H-T*S",lambda **v:delta(**v,kind="g")),
 r"dimensionless equilibrium constant":out("equilibrium_from_gibbs","K=exp(-standard Gibbs energy/RT)",lambda **v:delta(**v,kind="k"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
