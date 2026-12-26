# SPDX-License-Identifier: Apache-2.0
"""Ideal air-standard Otto, Diesel and Brayton efficiencies."""
from mmlu_r31q_support import *
def gamma(g):
    if not 1<g<=3:raise ValueError("specific heat ratio")
def otto(r,g):
    if not r>1:raise ValueError("compression ratio")
    gamma(g);return 1-float(r)**(1-float(g))
def diesel(r,k,g):
    if not 1<k<r:raise ValueError("cutoff below compression ratio")
    gamma(g);r,k,g=map(float,(r,k,g))
    return 1-(k**g-1)/(g*(k-1)*r**(g-1))
def brayton(p,g):
    if not p>1:raise ValueError("pressure ratio")
    gamma(g);return 1-float(p)**((1-float(g))/float(g))
def reversed_carnot(c,h,mode):
    positive(c,h-c)
    return (c if mode=="refrigerator" else h)/(h-c)
MODELS=(
 Model(r"cold-air-standard ideal otto cycle with constant specific heats",{"r":scalar("compression ratio"),"g":scalar("specific heat ratio|gamma")},{
 r"thermal efficiency":out("otto_thermal_efficiency","1 - compression ratio^(1-gamma)",otto,"rate",approx=True)}),
 Model(r"cold-air-standard ideal diesel cycle with constant specific heats",{"r":scalar("compression ratio"),"k":scalar("cutoff ratio"),"g":scalar("specific heat ratio|gamma")},{
 r"thermal efficiency":out("diesel_thermal_efficiency","air-standard Diesel efficiency including constant-pressure cutoff ratio",diesel,"rate",approx=True)}),
 Model(r"simple ideal brayton cycle with constant specific heats",{"p":scalar("compressor pressure ratio|pressure ratio"),"g":scalar("specific heat ratio|gamma")},{
 r"thermal efficiency":out("brayton_thermal_efficiency","1-pressure ratio^((1-gamma)/gamma)",brayton,"rate",approx=True)}),
 Model(r"reversible refrigerator and heat pump operating between fixed absolute-temperature reservoirs",{"c":unit("cold temperature","k"),"h":unit("hot temperature","k")},{
 r"refrigerator coefficient of performance":out("reversible_cop_cold","Tc/(Th-Tc) for reversible reversed heat engine",lambda **v:reversed_carnot(**v,mode="refrigerator")),
 r"heat pump coefficient of performance":out("reversible_cop_hot","Th/(Th-Tc) for reversible reversed heat engine",lambda **v:reversed_carnot(**v,mode="heat pump"))})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
