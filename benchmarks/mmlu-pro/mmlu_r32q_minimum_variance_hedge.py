# SPDX-License-Identifier: Apache-2.0
"""Optimal linear hedge for specified exposure covariance structure."""
from mmlu_r32q_support import *
def hedge(v,f,c,e,s):
    positive(v,f,e,s)
    if c*c>v*f:raise ValueError("invalid covariance")
    h=c/f;unhedged=v*e*e;res=(v-c*c/f)*e*e
    return h,h*e/s,res,unhedged,(unhedged-res)/unhedged
MODELS=(model(r"minimum-variance linear futures hedge for a long spot exposure with matching change units and unconstrained signed contracts",{"v":scalar("spot price change variance"),"f":scalar("futures price change variance"),"c":scalar("spot futures change covariance"),"e":scalar("spot exposure quantity"),"s":scalar("units per futures contract")},"min_variance_hedge","Minimize variance of spot change minus hedge times futures change.",hedge,(
("optimal short hedge ratio","number",False),("optimal signed short contract count before integer rounding","number",False),("hedged position variance","number",False),("unhedged position variance","number",False),("fraction of variance eliminated","rate",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
