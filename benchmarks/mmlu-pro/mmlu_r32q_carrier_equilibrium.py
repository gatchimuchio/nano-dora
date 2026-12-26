# SPDX-License-Identifier: Apache-2.0
"""Nondegenerate semiconductor carrier balances under complete ionization."""
from mmlu_r32q_support import *
def carrier(ni,nd,na,mn,mp,q):
    positive(ni,mn,mp,q);nonnegative(nd,na)
    net=nd-na;root=sqrt(net*net+4*ni*ni)
    # Stable minority evaluation avoids cancellation.
    maj=(abs(net)+root)/2;minor=ni*ni/maj
    n,p=(maj,minor) if net>=0 else (minor,maj)
    sig=q*(n*mn+p*mp)
    return n,p,sig,1/sig,"n-type" if net>0 else "p-type" if net<0 else "intrinsic"
MODELS=(model(r"nondegenerate semiconductor in thermal equilibrium with completely ionized donors and acceptors in consistent units",{"ni":scalar("intrinsic carrier concentration"),"nd":scalar("donor concentration"),"na":scalar("acceptor concentration"),"mn":scalar("electron mobility"),"mp":scalar("hole mobility"),"q":scalar("elementary charge magnitude")},"carrier_equilibrium","Charge neutrality and mass action determine both carriers and conductivity.",carrier,(
("electron concentration","number",True),("hole concentration","number",True),("electrical conductivity","number",True),("electrical resistivity","number",True),("conductivity type","label",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
