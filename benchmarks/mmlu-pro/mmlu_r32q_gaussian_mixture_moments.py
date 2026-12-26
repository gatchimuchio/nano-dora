# SPDX-License-Identifier: Apache-2.0
"""Exact first two moments of a finite Gaussian mixture."""
from mmlu_r32q_support import *
def mix(w,m,v,x):
    matching(w,m,v);total_prob(w);nonnegative(*v)
    mu=dot(w,m);within=dot(w,v);between=dot(w,tuple((z-mu)**2 for z in m));tot=within+between
    return mu,within,between,tot,tot+(mu-x)**2
MODELS=(model(r"finite gaussian mixture with specified component probabilities means and variances",{"w":vec("component probabilities"),"m":vec("component means"),"v":vec("component variances"),"x":scalar("reference value")},"gaussian_mixture","Law of total variance partitions component and between-mean variance; second moment about reference adds squared bias.",mix,(
("overall mean","number",False),("mean within-component variance","number",False),("between-component variance","number",False),("overall variance","number",False),("expected squared deviation from reference","number",False))),)

def infer(question,choices):return infer_models(question,choices,MODELS)
