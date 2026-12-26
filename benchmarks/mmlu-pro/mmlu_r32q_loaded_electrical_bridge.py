# SPDX-License-Identifier: Apache-2.0
"""Exact loaded four-arm bridge with general finite detector resistance."""
from mmlu_r32q_support import *
def bridge(u,a,b,c,d,r):
    positive(a,b,c,d,r)
    g=1/r
    x,y=solve_linear(((1/a+1/b+g,-g),(-g,1/c+1/d+g)),(u/a,u/c))
    cur=(u-x)/a+(u-y)/c
    return x,y,(x-y)/r,cur,u*cur
MODELS=(model(r"dc four-arm bridge with source across top and bottom and finite detector resistance between junctions",{"u":scalar("source voltage"),"a":scalar("upper left resistance"),"b":scalar("lower left resistance"),"c":scalar("upper right resistance"),"d":scalar("lower right resistance"),"r":scalar("detector resistance")},"loaded_bridge","Nodal Kirchhoff currents solve both junction voltages including detector loading.",bridge,(
("left junction potential above bottom","number",False),("right junction potential above bottom","number",False),("detector current from left to right","number",False),("source current from top","number",False),("total source power","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
