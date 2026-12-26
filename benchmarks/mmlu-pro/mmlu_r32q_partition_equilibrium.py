# SPDX-License-Identifier: Apache-2.0
"""Abstract immiscible solvent equilibrium mass balance without practical procedure."""
from mmlu_r32q_support import *
def partition(K,V,W,m,n):
    positive(K,V,W);nonnegative(m);n=integer(n,1,100)
    remaining=V/(V+K*W)
    left=bounded(m*remaining**n);single=m*V/(V+K*W*n)
    return remaining,left,m-left,single,single-left
MODELS=(model(r"abstract ideal equilibrium partition mass balance into fresh equal immiscible phases with constant concentration ratio",{"K":scalar("partition coefficient receiving over original"),"V":scalar("original phase volume"),"W":scalar("each receiving phase volume"),"m":scalar("initial solute amount"),"n":scalar("number of equilibration stages")},"partition_mass","Every ideal equilibrium stage retains fraction V/(V+KW); compare to one phase of equal total volume.",partition,(
("fraction remaining after one stage","rate",False),("amount remaining after all stages","number",False),("total transferred amount","number",False),("amount remaining in theoretical single combined phase comparison","number",False),("extra transfer amount relative to one combined phase","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
