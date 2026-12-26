# SPDX-License-Identifier: Apache-2.0
"""Aggregate epidemiological standardization (no clinical inference)."""
from mmlu_r31q_support import *
def direct(r,w):
    matching(r,w);probability(*r);total_prob(w)
    return dot(r,w)
def indirect(p,r,observed):
    matching(p,r);nonnegative(*p);probability(*r);nonnegative(observed)
    if observed>sum(p):raise ValueError("observed cases exceed population")
    exp=dot(p,r);positive(exp)
    return exp,observed/exp
MODELS=(
Model(r"direct standardization of population incidence proportions across strata with common observation interval",{
"r":vec("stratum specific incidence proportions"),"w":vec("standard population stratum weight fractions")},{
r"directly standardized incidence proportion":out("direct_standardization","Weighted sum of stratum-specific incidence proportions.",direct,"rate"),
r"directly standardized incidence per thousand":out("direct_standardization_thousand","Weighted incidence proportions times 1000.",lambda **k:1000*direct(**k))}),
Model(r"indirect standardization of aggregated disease counts across strata with common observation interval",{
"p":vec("study population counts by stratum"),"r":vec("reference incidence proportions by stratum"),"observed":scalar("observed total case count")},{
r"expected total case count at reference rates":out("indirect_standardization_expected","Dot product of study stratum sizes and reference rates.",lambda **k:indirect(**k)[0]),
r"standardized incidence ratio":out("indirect_standardization_ratio","Observed count divided by expected reference count.",lambda **k:indirect(**k)[1])}))
def infer(question,choices):return infer_models(question,choices,MODELS)
