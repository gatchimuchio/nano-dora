# SPDX-License-Identifier: Apache-2.0
"""Astronomical relative magnitudes, extinction correction and distance modulus."""
from mmlu_r32q_support import *
def phot(m,M,A,mref):
    nonnegative(A)
    mu=m-M-A
    if max(abs(mu),abs(m-mref))>80:raise ValueError("bounded magnitudes")
    d=10**(float(mu)/5+1);ratio=10**(-0.4*float(m-mref))
    return mu,d,ratio,m-A,m-M
MODELS=(model(r"astronomical apparent and absolute magnitudes with known band extinction and a reference apparent magnitude",{"m":scalar("observed apparent magnitude"),"M":scalar("absolute magnitude"),"A":scalar("band extinction in magnitudes"),"mref":scalar("reference apparent magnitude")},"stellar_distance","Extinction-corrected distance modulus and apparent flux ratio from logarithmic magnitude scale.",phot,(
("extinction-corrected distance modulus","number",False),("distance in parsecs","number",True),("observed flux ratio object to reference","number",True),("extinction-corrected apparent magnitude","number",False),("uncorrected apparent minus absolute magnitude","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
