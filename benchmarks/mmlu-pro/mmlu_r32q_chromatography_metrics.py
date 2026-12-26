# SPDX-License-Identifier: Apache-2.0
"""Analytical separation peak metric model with baseline widths."""
from mmlu_r32q_support import *
def peaks(t0,t1,t2,w1,w2):
    positive(t0,t1,t2,w1,w2)
    if not t0<t1<t2:raise ValueError("elution order")
    k1=(t1-t0)/t0;k2=(t2-t0)/t0
    return k1,k2,k2/k1,2*(t2-t1)/(w1+w2),16*(t2/w2)**2
MODELS=(model(r"chromatographic two-peak analysis using retention times dead time and baseline peak widths",{"t0":scalar("dead time"),"t1":scalar("first retention time"),"t2":scalar("second retention time"),"w1":scalar("first baseline width"),"w2":scalar("second baseline width")},"chromatographic_metrics","Adjusted retention relative to dead time; baseline-width resolution and second-peak plate number.",peaks,(
("first retention factor","number",False),("second retention factor","number",False),("selectivity factor","number",False),("peak resolution","number",False),("second peak theoretical plate number","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
