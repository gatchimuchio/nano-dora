# SPDX-License-Identifier: Apache-2.0
"""competitive market with linear inverse curves and constant marginal external damage."""
from mmlu_r31q_support import *
def equilibrium(a,b,c,d,e):
    positive(b);nonnegative(c,d,e)
    if a<=c+e:raise ValueError("interior equilibria required")
    qp=(a-c)/(b+d);qs=(a-c-e)/(b+d)
    return qp,qs,e,(qp-qs)*e/2,c+d*qs,c+d*qs+e
MODELS=(Model(r"competitive market with a linear inverse demand and linear private marginal cost and constant marginal external damage",{
"a":scalar("inverse demand intercept"),"b":scalar("positive inverse demand slope magnitude"),"c":scalar("private marginal cost intercept"),"d":scalar("private marginal cost slope"),"e":scalar("constant marginal external damage")},{
q:out("externality_"+str(i),"equate marginal benefit with private/social marginal cost, then calculate the externality triangle.",lambda i=i,**k:equilibrium(**k)[i]) for i,q in enumerate(("unregulated equilibrium quantity","socially efficient quantity","efficient pigouvian tax per unit","unregulated deadweight loss","efficient price received by producers","efficient price paid by consumers"))}),)
def infer(question,choices):return infer_models(question,choices,MODELS)
