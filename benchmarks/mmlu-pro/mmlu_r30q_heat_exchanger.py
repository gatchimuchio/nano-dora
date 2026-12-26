# SPDX-License-Identifier: Apache-2.0
"""LMTD and effectiveness-NTU heat exchange calculations."""
from mmlu_r30q_support import *

def lmtd(a,b,u,A,kind):
    positive(a,b,u,A)
    L=float(a) if a==b else float(a-b)/math.log(float(a/b))
    return L if kind=="lmtd" else float(u*A)*L

def ntu(h,c,u,A,delta,geometry,what):
    positive(h,c,u,A,delta)
    cap=float(min(h,c));r=float(min(h,c)/max(h,c));n=float(u*A)/cap
    if geometry=="parallel":eff=-math.expm1(-n*(1+r))/(1+r)
    elif r==1:eff=n/(1+n)
    else:
        x=math.exp(-n*(1-r));eff=(1-x)/(1-r*x)
    if what=="effectiveness":return eff
    if what=="ntu":return n
    return cap*float(delta)*eff

MODELS=(
 Model(r"steady ideal heat exchanger with no correction to log mean temperature difference",{"a":unit("first terminal temperature difference","k","kelvin"),"b":unit("second terminal temperature difference","k","kelvin"),"u":unit("overall heat transfer coefficient","w/m^2/k"),"A":unit("heat transfer area","m^2")},{
 r"log mean temperature difference|lmtd":out("heat_exchanger_lmtd","logarithmic mean of positive terminal differences; continuous equal-limit case",lambda **v:lmtd(**v,kind="lmtd"),units=("k","kelvin"),approx=True),
 r"heat transfer rate(?: in watts)?":out("heat_exchanger_ua","Q=U*A*LMTD with stated correction assumption",lambda **v:lmtd(**v,kind="heat"),units=("w","watts"),approx=True)}),
)+tuple(Model(r"ideal "+geo+r" heat exchanger under the effectiveness-ntu model",{"h":unit("hot side heat capacity rate","w/k"),"c":unit("cold side heat capacity rate","w/k"),"u":unit("overall heat transfer coefficient","w/m^2/k"),"A":unit("heat transfer area","m^2"),"delta":unit("inlet temperature difference","k","kelvin")},{
 r"effectiveness":out("heat_exchanger_"+geo+"_effectiveness","effectiveness-NTU formula for explicitly declared flow arrangement",lambda geo=geo,**v:ntu(**v,geometry=geo,what="effectiveness"),kind="rate",approx=True),
 r"number of transfer units|ntu":out("heat_exchanger_ntu","UA divided by smaller heat capacity rate",lambda geo=geo,**v:ntu(**v,geometry=geo,what="ntu"),approx=True),
 r"heat transfer rate(?: in watts)?":out("heat_exchanger_"+geo+"_rate","epsilon times minimum heat capacity rate times inlet temperature difference",lambda geo=geo,**v:ntu(**v,geometry=geo,what="rate"),units=("w","watts"),approx=True)
}) for geo in ("parallel","counterflow"))
def infer(question,choices):return infer_models(question,choices,MODELS)
