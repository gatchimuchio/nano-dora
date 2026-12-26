# SPDX-License-Identifier: Apache-2.0
"""Ideal dilute analytical chemistry model for monoprotonic acid speciation."""
from mmlu_r31q_support import *
def fractions(ph,pka):
    if abs(ph-pka)>30:raise ValueError("limited exponential range")
    ratio=10**float(ph-pka)
    return 1/(1+ratio),ratio/(1+ratio),ratio
def buffer(ph,pka,c):
    positive(c);acid,base,_=fractions(ph,pka)
    return float(c)*acid,float(c)*base,math.log(10)*float(c)*acid*base
MODELS=(
Model(r"ideal dilute aqueous monoprotic acid conjugate base equilibrium with known ph and pka",{"ph":scalar("ph"),"pka":scalar("acid pka")},{
q:out("acid_speciation_"+str(i),"Henderson-Hasselbalch ratio and normalized acid/base fractions.",lambda i=i,**k:fractions(**k)[i],kind,approx=True) for i,(q,kind) in enumerate((("undissociated acid fraction","rate"),("conjugate base fraction","rate"),("conjugate base to undissociated acid concentration ratio","number")))}),
Model(r"ideal dilute monoprotic buffer ignoring solvent contribution to buffer capacity",{"ph":scalar("ph"),"pka":scalar("acid pka"),"c":scalar("total analytical acid concentration in moles per liter")},{
q:out("acid_buffer_"+str(i),"Apply acid/base speciation fractions to total concentration and buffer capacity.",lambda i=i,**k:buffer(**k)[i],approx=True) for i,q in enumerate(("undissociated acid concentration in moles per liter","conjugate base concentration in moles per liter","acid pair buffer capacity in moles per liter per ph unit"))}))
def infer(question,choices):return infer_models(question,choices,MODELS)
