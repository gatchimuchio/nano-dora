# SPDX-License-Identifier: Apache-2.0
"""Generic independent uniform sampling coverage model under Poisson approximation."""
from mmlu_r32q_support import *
def coverage(n,L,G,k):
    integer(n,0,10**12);positive(L,G);k=integer(k,0,1000)
    if L>G:raise ValueError("segment length")
    lam=n*L/G
    if lam>500:raise ValueError("bounded Poisson")
    p=math.exp(-float(lam));term=p
    for j in range(1,k+1):term*=float(lam)/j
    return lam,p,1-p,term,G*p
MODELS=(model(r"ideal uniform independent sequencing read coverage of an abstract reference under poisson approximation",{"n":scalar("read count"),"L":scalar("read length"),"G":scalar("reference length"),"k":scalar("target coverage multiplicity")},"poisson_read_coverage","Mean read coverage and Poisson probabilities at one location.",coverage,(
("mean coverage","number",False),("probability a base is uncovered","rate",True),("probability of coverage at least once","rate",True),("probability of exactly target coverage multiplicity","rate",True),("expected number of uncovered bases","number",True))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
