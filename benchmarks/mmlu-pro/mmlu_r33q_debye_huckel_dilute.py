# SPDX-License-Identifier: Apache-2.0
"""Educational dilute electroneutral ionic strength and limiting-law activity coefficients."""
from mmlu_r33q_support import *
def calc(c,z,a,i,j):
    matching(c,z);positive(*c,a);z=ints(z,-8,8);i,j=integer(i,1,len(z))-1,integer(j,1,len(z))-1
    if any(v==0 for v in z) or dot(c,z)!=0 or z[i]<=0 or z[j]>=0:raise ValueError("ionic electroneutrality and opposite selected ions")
    I=sum(x*y*y for x,y in zip(c,z))/2
    if I>F(1,100):raise ValueError("dilute model")
    gam=lambda k:10**(-float(a)*z[k]**2*sqrt(I))
    w1,w2=abs(z[j]),abs(z[i]);mean=(gam(i)**w1*gam(j)**w2)**(1/(w1+w2))
    return I,sum(c),gam(i),gam(j),mean
MODELS=(model('ideal dilute electroneutral electrolyte using limiting debye huckel base ten activity law',{"c":vec("ionic molar concentrations"),"z":vec("ionic signed charge numbers"),"a":scalar("debye huckel constant a"),"i":scalar("cation index"),"j":scalar("anion index")},'debye_huckel_dilute','Educational dilute electroneutral ionic strength and limiting-law activity coefficients.',calc,
(('ionic strength', 'number', False), ('total ionic molar concentration', 'number', False), ('activity coefficient of selected cation', 'number', True), ('activity coefficient of selected anion', 'number', True), ('stoichiometric mean ionic activity coefficient of selected salt', 'number', True))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
